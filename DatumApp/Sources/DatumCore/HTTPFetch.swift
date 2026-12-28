import Foundation

/// 带**状态码校验**的 HTTP GET（async）—— 直连 `URLSession` 的**唯一**出口。
///
/// ## 为什么必须有这个文件
/// 直连 `URLSession` 时若把 `URLResponse` 扔掉（`let (data, _) = …`），
/// **任何状态码都被当成成功**：403 / 500 返回的 **HTML 错误页会被当数据去解析** ——
/// 表现是"这只票没数据"或"解析出 0 条"，而**不是报错**。这类故障最难查：
/// 数据源挂了，界面看起来只是"今天票少"。
///
/// ## 用法
///
/// ```swift
/// let data = try await HTTPFetch.get(req)                       // ✅ 非 2xx 抛错
/// let (data, _) = try await URLSession.shared.data(for: req)    // ❌ 状态码被丢掉
/// ```
///
/// ⚠ **只在 2xx 时返回**。调用方照旧 `do/catch` 后 `return nil`。
/// ⚠ 禁止直连 `URLSession` 丢掉响应 —— 一律走本函数。
public enum HTTPFetch {

    /// 取数失败的原因（**带上状态码与响应体开头**，便于分辨"403 限流"与"500 源故障"）
    public struct Failure: Swift.Error, CustomStringConvertible {
        public let message: String
        public var description: String { message }
    }

    /// ⚠ **可注入的 session**（默认 `nil` ⇒ 用 `.shared`，行为不变）。
    ///
    /// ## 为什么需要
    /// 没有注入点时，`get()` 里那三段分支（非 HTTP 响应 / 非 2xx / 2xx）
    /// 无法离线覆盖 —— 而它们恰恰是数据源故障时最常走的路径
    /// （403 限流 / 500 源故障 / 代理注入 HTML 错误页）。
    ///
    /// ## 怎么用（测试里）
    /// ```swift
    /// HTTPFetch.sessionOverride = URLSession(configuration: .ephemeral)  // 配 protocolClasses
    /// defer { HTTPFetch.sessionOverride = nil }
    /// ```
    /// 用 `URLProtocol` 子类拦截，不发真实请求 ⇒ 离线可测、结果确定。
    ///
    /// ## 为什么用 `nonisolated(unsafe)` 而不是 actor
    /// 它是**测试专用的逃逸口**，生产代码永远不写。`URLSession` 在 macOS 上属 Foundation，
    /// **不违反** `CoreLayeringTests` 的 `bannedImports`（那里只禁 SwiftUI/AppKit/Cocoa/
    /// Observation/Charts/UserNotifications）。
    nonisolated(unsafe) public static var sessionOverride: URLSession?

    /// 实际使用的 session（有 override 用 override）。
    static var activeSession: URLSession { sessionOverride ?? .shared }

    /// POST JSON → 响应体。与 `get` 共用同一套状态码校验与可注入 session。
    public static func postJSON(_ url: URL, body: [String: Any], referer: String,
                                timeout: TimeInterval = 10) async throws -> Data {
        var request = URLRequest(url: url, timeoutInterval: timeout)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue(referer, forHTTPHeaderField: "Referer")
        request.setValue("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", forHTTPHeaderField: "User-Agent")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        return try await get(request)
    }

    /// GET → 响应体。非 2xx / 非 HTTP 响应 → **抛错**。
    ///
    /// ⚠ 3xx 不用特判：`URLSession` 默认跟随重定向，这里拿到的是**最终**响应。
    ///   若某天真需要"不跟随"，那要改 `URLSessionConfiguration`，不是改这里。
    ///
    /// `directFallback: true`：先用系统通道（含系统代理/共享连接池）；若遇连接被掐断
    /// （`-1005 networkConnectionLost` 等），再用**禁用代理的全新 ephemeral session** 直连重试。
    /// 2026-12-28 实盘复现：系统代理下 `push2his.eastmoney.com/trends2` 共享 session 持续 -1005，
    /// 而禁用代理直连可用（偶发一次失败，换新连接即可恢复）—— 最多换 4 次新连接兜底；
    /// 测试注入 `sessionOverride` 时不触发。
    public static func get(_ request: URLRequest, directFallback: Bool = false) async throws -> Data {
        do {
            return try await getOnce(request, session: activeSession)
        } catch let error as URLError
            where directFallback && sessionOverride == nil && directFallbackCodes.contains(error.code) {
            var lastError = error
            for attempt in 0..<4 {
                if attempt > 0 {
                    try? await Task.sleep(nanoseconds: UInt64(120_000_000 * attempt))
                }
                let cfg = URLSessionConfiguration.ephemeral
                cfg.connectionProxyDictionary = ["HTTPEnable": 0, "HTTPSEnable": 0, "SOCKSEnable": 0]
                let session = URLSession(configuration: cfg)
                do {
                    defer { session.finishTasksAndInvalidate() }
                    return try await getOnce(request, session: session)
                } catch let retryError as URLError where directFallbackCodes.contains(retryError.code) {
                    lastError = retryError
                }
            }
            throw lastError
        }
    }

    private static let directFallbackCodes: Set<URLError.Code> = [
        .networkConnectionLost, .timedOut, .cannotConnectToHost, .cannotFindHost,
    ]

    private static func getOnce(_ request: URLRequest, session: URLSession) async throws -> Data {
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse else {
            throw Failure(message: "响应不是 HTTPURLResponse（拿不到状态码）")
        }
        guard (200...299).contains(http.statusCode) else {
            // ⚠ 不带响应体原文（2026-10-16 审查 B4）：原先取"前 80 字节"塞进错误文案，
            //   而这个 `Failure.message` 会经 `errorDescription` 一路冒到
            //   **toast 与系统通知**（`Scheduler` 的失败通知直接用它）——
            //   于是代理门户/认证页面的 HTML（可能含 URL query、会话参数）
            //   会被写进用户可见通道并长期留在通知中心。
            //   状态码 + Content-Type + 字节数已经足够分辨"限流页 / 错误页 / 空体"。
            let ctype = http.value(forHTTPHeaderField: "Content-Type") ?? "未知"
            throw Failure(message: "HTTP \(http.statusCode)（非 2xx → 不把响应体当数据解析）"
                          + "；类型 \(ctype) · \(data.count) 字节")
        }
        return data
    }
}
