import Foundation

/// 行情接口池 —— **运行时选源**。
///
/// ## 解决的问题
/// 2026-10-30 实测：东财 `push2`/`push2delay` 对同一出口间歇性空回包；
/// 2026-12-29 复测：`push2delay2` 的 A 股快照滞后约 15 分钟（不能再进实时行情池），
/// 实时主机改走 `eastmoneyRealtimeHosts` 多主机降级链。三家源的"谁最快最稳"会随出口、
/// 时段、源侧限流变化 —— 写死任何一家都会在它挂时整页没价。
///
/// ## 延时源拦截（2026-12-29 实盘事故）
/// 批量行情曾粘在东财 `push2delay2` 上：外层看板/持仓读 `Store.liveQuotes` 拿到 15 分钟前的旧价，
/// 点进详情却走 `single`（硬偏好涨跌停价 → 腾讯）看到实时价，出现"外面还是红的、里面已跌很多"。
/// 除把延时主机从源头剔除，这里再兜底：A 股盘中若某源返回的快照**过半时间戳滞后 ≥ 300s**，
/// 先试下一源；只有所有源都滞后时才退回第一份旧价（总比整页空着好）。
///
/// ## 选路规则（顺序即优先级）
/// 1. **硬过滤**：不满足市场能力（A股/港股/指数）的源直接出局；
/// 2. **冷却**：连续 3 败的源冷却 120s（除非全部候选都在冷却 —— 那时宁可选最不坏的）；
/// 3. **排序**：`ProviderHealth.score`（成功率 50% + 速度 25% + 新鲜度 25%）
///    + **软偏好加成**（能提供调用方想要的字段 +0.15）；
/// 4. **粘性**：当前源只要分数不低于最优的 85% 就不换 —— 防止两家分差在抖动带里来回切；
/// 5. **失败切换**：当前源抛错/空响应 → 立刻试下一家，并写 `data_source_logs`。
///
/// ## 探测
/// 交易时段每 5 分钟用 `sh000001` 探一次**所有**源，更新健康分。
/// 探针活在后台任务里，不进前台请求路径 —— 用户点开时选的已经是"上次测出来的最好那家"。
public actor QuotePool {

    public static let shared = QuotePool()

    /// 默认源顺序只是**冷启动先验**，之后完全由健康分决定
    public static var defaultProviders: [any QuoteProvider] {
        [TencentQuoteProvider(), EastmoneyQuoteProvider(), SinaQuoteProvider()]
    }

    public struct Outcome: Sendable {
        public let quotes: [String: StockQuote]
        public let provider: String?
        public let failures: [String: String]
        public var isEmpty: Bool { quotes.isEmpty }
    }

    public struct ProviderStatus: Sendable {
        public let id: String
        public let capabilities: [String]
        public let score: Double
        public let successRate: Double
        public let latencyMilliseconds: Double
        public let lagSeconds: Double?
        public let coolingDown: Bool
        public let lastFailure: String?
    }

    private let providers: [any QuoteProvider]
    private var health: [String: ProviderHealth]
    /// 每个"能力组合"当前选中的源（粘性记忆）
    private var preferred: [String: String] = [:]
    private var lastProbeAt: Date?
    private var probing = false
    /// 各源当日是否已写实时行情成功心跳（每个源每天一条，避免轮询刷屏）。
    private var heartbeatDays: [String: String] = [:]

    /// 探针间隔：5 分钟（三家 × 1 只票 = 3 次请求，成本可忽略）
    public static let probeInterval: TimeInterval = 300
    /// 软偏好加成：有能力给字段但并非必需时，压过一点速度差
    static let softBonus: Double = 0.15
    /// 粘性阈值：当前源分数 ≥ 最优 × 0.85 就不换
    static let stickiness: Double = 0.85

    public init(providers: [any QuoteProvider] = QuotePool.defaultProviders) {
        self.providers = providers
        var h: [String: ProviderHealth] = [:]
        for p in providers { h[p.id] = ProviderHealth() }
        self.health = h
    }

    // MARK: - 取数

    public func quotes(_ symbols: [String],
                       requiring hard: QuoteCapabilities = [],
                       preferring soft: QuoteCapabilities = [],
                       now: Date = Date()) async -> Outcome {
        guard !symbols.isEmpty else { return Outcome(quotes: [:], provider: nil, failures: [:]) }
        let need = QuoteSymbol.capabilities(for: symbols).union(hard)
        let candidates = providers.filter { $0.capabilities.isSuperset(of: need) }
        guard !candidates.isEmpty else {
            DataSources.logDataSource("quote_pool", "no_provider",
                                      "没有源满足能力 [\(need.labels.joined(separator: ","))]")
            return Outcome(quotes: [:], provider: nil,
                           failures: ["*": "没有源满足能力 \(need.labels)"])
        }

        // 粘性记忆按「市场能力 + 软偏好」分开记：同一个市场组合，自选批量要估值字段、
        // 指数刷新不要，不能互相污染（否则一边把源粘到新浪，另一边也跟着缺字段）。
        let key = "\(need.rawValue)-\(soft.rawValue)"
        let ordered = order(candidates, key: key, soft: soft, now: now)
        let allCooling = ordered.allSatisfy { health[$0.id]?.isCoolingDown(now) ?? false }

        var failures: [String: String] = [:]
        var staleFallback: (provider: String, quotes: [String: StockQuote])?
        for p in ordered {
            if !allCooling, health[p.id]?.isCoolingDown(now) == true {
                failures[p.id] = "冷却中"
                continue
            }
            let started = Date()
            do {
                let q = try await p.fetchQuotes(symbols)
                guard !q.isEmpty else { throw QuoteProviderError.empty }
                let latency = Date().timeIntervalSince(started)
                // 批量/指数请求：《≥2 只》才启用延时拦截 —— 单只详情可能是停牌股（快照天然很旧），
                // 逐源重试既浪费请求又会把旧价判成"源故障"。
                if symbols.count >= 2, isStaleForTrading(q, now: now) {
                    let lag = medianLag(q, now: now)
                    health[p.id]?.recordSuccess(latency: latency, lag: lag, now: now)
                    failures[p.id] = "行情滞后 \(Int(lag ?? 0))s（延时快照）"
                    DataSources.logDataSource(
                        "quote_pool", "stale_skipped",
                        "\(p.id) \(symbols.count) 只：中位滞后 \(Int(lag ?? 0))s，"
                        + "疑似延时源，继续尝试下一源")
                    if staleFallback == nil { staleFallback = (p.id, q) }
                    continue
                }
                health[p.id]?.recordSuccess(latency: latency, lag: medianLag(q), now: now)
                recordHeartbeatIfNeeded(providerID: p.id, count: symbols.count, latency: latency)
                let previous = preferred[key]
                preferred[key] = p.id
                if let previous = previous, previous != p.id {
                    DataSources.logDataSource(
                        "quote_pool", "switched",
                        "\(symbols.count) 只：\(previous) → \(p.id)（\(p.id) "
                        + String(format: "%.0fms", latency * 1000)
                        + "，此前失败：\(failures.map { "\($0.key)=\($0.value)" }.joined(separator: "；"))）")
                }
                return Outcome(quotes: q, provider: p.id, failures: failures)
            } catch {
                let reason = String(describing: error)
                health[p.id]?.recordFailure(reason, now: Date())
                failures[p.id] = reason
                DataSources.logDataSource(
                    "quote_pool", "provider_failed",
                    "\(p.id) \(symbols.count) 只失败：\(reason)")
            }
        }

        // 全部源都滞后：退回第一份旧价（比空着好），但不写入 preferred —— 下一轮仍优先试新鲜源。
        if let fallback = staleFallback {
            DataSources.logDataSource("quote_pool", "all_stale",
                                      "\(symbols.count) 只：全部源行情滞后，退回 \(fallback.provider) 旧快照")
            return Outcome(quotes: fallback.quotes, provider: fallback.provider, failures: failures)
        }
        preferred[key] = nil
        DataSources.logDataSource("quote_pool", "all_failed",
                                  "\(symbols.count) 只全部源失败："
                                  + failures.map { "\($0.key)=\($0.value)" }.joined(separator: "；"))
        return Outcome(quotes: [:], provider: nil, failures: failures)
    }

    /// 盘中「延时快照」判定：交易时段内，若一批行情里**过半**（严格多数）带时间戳的快照
    /// 落后当前时刻 ≥ `staleLagThreshold`，判为延时源。
    ///
    /// · 用严格多数而不是 `medianLag`：2 只票里 1 只停牌 + 1 只正常 → 1/2 不算滞后，
    ///   不会把含停牌股的正常批量误杀；
    /// · 只在 A 股交易时段生效：午休/收盘后/周末快照本来就停在上一刻，不算滞后；
    /// · 无时间戳的源无从判断 → 放行。
    static let staleLagThreshold: TimeInterval = 300

    func isStaleForTrading(_ quotes: [String: StockQuote], now: Date = Date(),
                           isTradingDay: Bool? = nil) -> Bool {
        let tradingDay = isTradingDay ?? (!ChinaTime.isWeekend(now)
            && (TradingCalendarSource.cachedIsTradingDay(now) ?? true))
        guard tradingDay,
              AlertWindow.inSession(minuteOfDay: ChinaTime.minutesOfDay(now)) else { return false }
        let lags = quotes.values.compactMap { q -> TimeInterval? in
            guard let t = q.quoteTime else { return nil }
            return max(0, now.timeIntervalSince(t))
        }
        guard !lags.isEmpty else { return false }
        let stale = lags.filter { $0 >= Self.staleLagThreshold }.count
        return stale * 2 > lags.count
    }

    /// 按健康分排序 + 粘性。`internal` 供单测直接调用。
    ///
    /// **软偏好优先于健康分**：只要候选里有能补上 `soft` 字段的源（如腾讯/东财的
    /// 换手率、量比），就先在它们里面按健康分排序；没有该字段的源（新浪）只作兜底。
    /// 否则新浪一旦延迟更低就成了首选，自选里的换手率/量比会整列变「—」——
    /// 2026-12-21 实机就是 `tencent → sina` 后两列全空（`data_source_logs` 48121-48123）。
    /// 多个软字段按「覆盖位数」加成：腾讯（量比+换手+涨跌停价）> 东财（量比+换手）> 新浪（无）。
    func order(_ candidates: [any QuoteProvider], key: String,
               soft: QuoteCapabilities, now: Date) -> [any QuoteProvider] {
        func coverage(_ p: any QuoteProvider) -> Int {
            soft.isEmpty ? 0 : (p.capabilities.rawValue & soft.rawValue).nonzeroBitCount
        }
        func tier(_ p: any QuoteProvider) -> Int { coverage(p) > 0 ? 1 : 0 }
        func score(_ p: any QuoteProvider) -> Double {
            (health[p.id]?.score(now: now) ?? 0)
                + Double(coverage(p)) * Self.softBonus
        }
        var sorted = candidates.sorted {
            let ta = tier($0), tb = tier($1)
            if ta != tb { return ta > tb }
            let sa = score($0), sb = score($1)
            if sa != sb { return sa > sb }
            return $0.id < $1.id
        }
        guard let current = preferred[key],
              let idx = sorted.firstIndex(where: { $0.id == current }), idx > 0,
              // 粘性只在同一能力档内生效：当前源没有所需字段时不能靠粘性压住有字段的源。
              tier(sorted[idx]) == tier(sorted[0]) else {
            return sorted
        }
        let best = score(sorted[0])
        if score(sorted[idx]) >= best * Self.stickiness {
            let item = sorted.remove(at: idx)
            sorted.insert(item, at: 0)
        }
        return sorted
    }

    /// 一批行情里"行情时间戳落后现在"的中位数（秒）。`nil` = 全部没有时间戳。
    ///
    /// 为什么取中位数而不是最大值：自选里可能有停牌股，它们的快照停在停牌前 ——
    /// 用最大值会把"源很新"误判成"源很旧"。中位数对少数离群值不敏感。
    func medianLag(_ quotes: [String: StockQuote], now: Date = Date()) -> TimeInterval? {
        let lags = quotes.values.compactMap { q -> TimeInterval? in
            guard let t = q.quoteTime else { return nil }
            return max(0, now.timeIntervalSince(t))
        }.sorted()
        guard !lags.isEmpty else { return nil }
        return lags[lags.count / 2]
    }

    // MARK: - 实时行情成功心跳

    /// 腾讯实时行情成功 → 每个自然日补一条 `tencent|quote_ok` 心跳。
    /// 新鲜度里的腾讯此前只认收盘后的 `full_scan`，盘中会被误报「落后 1 个交易日」。
    private func recordHeartbeatIfNeeded(providerID: String, count: Int, latency: TimeInterval) {
        guard providerID == "tencent" else { return }
        let today = ChinaTime.day()
        guard heartbeatDays[providerID] != today else { return }
        heartbeatDays[providerID] = today
        DataSources.logDataSource(
            providerID, "quote_ok",
            "实时行情成功 \(count) 只（\(String(format: "%.0fms", latency * 1000))）")
    }

    // MARK: - 探针

    /// 交易时段每 `probeInterval` 秒探一次所有源。调用方负责"是否在时段内"的门控。
    public func probeIfNeeded(force: Bool = false) async {
        if !force, let last = lastProbeAt, Date().timeIntervalSince(last) < Self.probeInterval {
            return
        }
        guard !probing else { return }
        probing = true
        lastProbeAt = Date()
        defer { probing = false }

        for p in providers {
            let started = Date()
            do {
                let q = try await p.fetchQuotes(["sh000001"])
                guard !q.isEmpty else { throw QuoteProviderError.empty }
                let latency = Date().timeIntervalSince(started)
                health[p.id]?.recordSuccess(latency: latency,
                                            lag: medianLag(q), now: Date())
                recordHeartbeatIfNeeded(providerID: p.id, count: 1, latency: latency)
            } catch {
                health[p.id]?.recordFailure(String(describing: error), now: Date())
            }
        }
    }

    // MARK: - 诊断

    public func status() -> [ProviderStatus] {
        let now = Date()
        return providers.map { p in
            let h = health[p.id] ?? ProviderHealth()
            return ProviderStatus(
                id: p.id,
                capabilities: p.capabilities.labels,
                score: h.score(now: now),
                successRate: h.successRate,
                latencyMilliseconds: h.ewmaLatency * 1000,
                lagSeconds: h.lastLag,
                coolingDown: h.isCoolingDown(now),
                lastFailure: h.lastFailureReason
            )
        }.sorted { $0.score > $1.score }
    }

    /// 当前每个能力组合选中的源（诊断页显示"现在实际在用哪家"）
    public func currentProviders() -> [String: String] { preferred }

    /// 单测用：直接改健康度（生产代码不要调）
    func setHealth(_ h: ProviderHealth, for id: String) { health[id] = h }

    func healthSnapshot(for id: String) -> ProviderHealth? { health[id] }
}
