import Foundation

// MARK: - 提醒市场归属（六批：全球行情并入自选 / 提醒）
//
// 各市场的交易时段各自独立，一律按**当地时区**的本地分钟判定：
//   · A 股：北京时间 09:30–11:30 / 13:00–15:00；
//   · 港股：香港时间 09:30–12:00 / 13:00–16:00；
//   · 美股：美东时间 09:30–16:00；
//   · 日股：东京时间 09:00–11:30 / 12:30–15:30（2024-11 起全天延长至 15:30）；
//   · 韩股：首尔时间 09:00–15:30；
//   · 台股：台北时间 09:00–13:30；
//   · 印股：孟买时间 09:15–15:30；
//   · 德股 / 法股：柏林 / 巴黎时间 09:00–17:30；
//   · 英股：伦敦时间 08:00–16:30；
//   · 美元指数：美东电子盘，周日 18:00 至周五 17:00，每日 17:00–20:00 休市；
//   · 期货：以北京时间近似全天（夜盘延续到周六凌晨，覆盖周五夜盘）。
// 夏令时由系统时区数据库自动换算。
// 判据仍然只有 `AlertEval` 一份；本文件只负责把「现在」换算成对应市场的
// 本地日期 / 分钟，以及每个市场「开盘 / 尾盘」对应的本地分钟区间。

public enum AlertMarket: String, CaseIterable, Sendable {
    case cn
    case hk
    case us
    case jp
    case kr
    case tw
    case india
    case de
    case uk
    case fr
    case usdx
    case futures
}

/// 提醒所属市场的唯一路由。
///
/// 全球目录只覆盖精选标的；港股个股（如 `00700`）走既有港股代码体系，
/// 不能因为不在全球目录就回落成 A 股。目录里尚未映射到独立交易时段的全球指数
/// 沿用 `.futures` 作占位哨兵（见 `GlobalInstrument.alertMarket`），这里返回 `nil`：
/// 提醒宁可明确不支持，也不能拿「期货全天」去评估闭市旧行情。
public enum AlertMarketResolver {
    public static func market(forWatchCode code: String) -> AlertMarket? {
        if let instrument = GlobalMarketCatalog.instrument(forWatchCode: code) {
            if instrument.tab == .globalIndices, instrument.alertMarket == .futures {
                return nil
            }
            return instrument.alertMarket
        }
        return StockQuotes.inferMarket(code: code) == "hk" ? .hk : .cn
    }

    public static func unsupportedMessage(forWatchCode code: String) -> String? {
        guard market(forWatchCode: code) == nil else { return nil }
        return "该指数所属市场的独立交易时段尚未接入，暂不能新增提醒；可先清空已有提醒。"
    }
}

public extension AlertWindow {
    /// 按市场取覆盖的本地分钟区间。
    ///
    /// · A 股：沿用原有 `minuteRanges`（唯一的 A 股时段定义）
    /// · 港股：全天 09:30–12:00 / 13:00–16:00；开盘前 30 分钟 / 收盘前 30 分钟
    /// · 美股：全天 09:30–16:00（美东本地分钟）；开盘前 30 分钟 / 收盘前 30 分钟
    /// · 日 / 韩 / 台 / 印 / 德 / 法 / 英股：按各自市场本地时间；开盘前 30 分钟 / 收盘前 30 分钟
    /// · 美元指数：美东电子盘 20:00–次日 17:00（17:00–20:00 休市，周日 18:00 开盘）；
    ///            开盘 = 周日 18:00–18:30 或 周一至周四 20:00–20:30 / 尾盘 = 16:30–17:00
    /// · 期货：随时 = 全天；开盘 / 尾盘按北京时间日盘 09:00–10:00 / 14:30–15:00
    func contains(minuteOfDay m: Int, market: AlertMarket) -> Bool {
        switch market {
        case .cn:
            return contains(minuteOfDay: m)
        case .hk:
            switch self {
            case .anytime: return [570...720, 780...960].contains { $0.contains(m) }
            case .open:    return (570...600).contains(m)
            case .tail:    return (930...960).contains(m)
            }
        case .us:
            switch self {
            case .anytime: return (570...960).contains(m)
            case .open:    return (570...600).contains(m)
            case .tail:    return (930...960).contains(m)
            }
        case .jp:
            // 09:00–11:30 / 12:30–15:30 JST
            switch self {
            case .anytime: return [540...690, 750...930].contains { $0.contains(m) }
            case .open:    return (540...570).contains(m)
            case .tail:    return (900...930).contains(m)
            }
        case .kr:
            // 09:00–15:30 KST
            switch self {
            case .anytime: return (540...930).contains(m)
            case .open:    return (540...570).contains(m)
            case .tail:    return (900...930).contains(m)
            }
        case .tw:
            // 09:00–13:30 台北时间
            switch self {
            case .anytime: return (540...810).contains(m)
            case .open:    return (540...570).contains(m)
            case .tail:    return (780...810).contains(m)
            }
        case .india:
            // 09:15–15:30 IST
            switch self {
            case .anytime: return (555...930).contains(m)
            case .open:    return (555...585).contains(m)
            case .tail:    return (900...930).contains(m)
            }
        case .de, .fr:
            // 09:00–17:30 CET / CEST
            switch self {
            case .anytime: return (540...1050).contains(m)
            case .open:    return (540...570).contains(m)
            case .tail:    return (1020...1050).contains(m)
            }
        case .uk:
            // 08:00–16:30 伦敦时间
            switch self {
            case .anytime: return (480...990).contains(m)
            case .open:    return (480...510).contains(m)
            case .tail:    return (960...990).contains(m)
            }
        case .usdx:
            // 美东电子盘：周日 18:00（1080）–周五 17:00（1020），每日 17:00–20:00 休市
            switch self {
            case .anytime: return [0...1020, 1080...1439].contains { $0.contains(m) }
            case .open:    return [1080...1110, 1200...1230].contains { $0.contains(m) }
            case .tail:    return (990...1020).contains(m)
            }
        case .futures:
            switch self {
            case .anytime: return (0...1439).contains(m)
            case .open:    return (540...600).contains(m)
            case .tail:    return (870...900).contains(m)
            }
        }
    }
}

/// 跨市场的本地日期 / 时刻换算（纯函数，可离线单测）。
public enum GlobalMarketSession {

    private static func makeCalendar(_ identifier: String) -> Calendar {
        var c = Calendar(identifier: .gregorian)
        c.timeZone = TimeZone(identifier: identifier) ?? TimeZone(identifier: "UTC")!
        return c
    }

    private static let nyCalendar = makeCalendar("America/New_York")
    private static let hkCalendar = makeCalendar("Asia/Hong_Kong")
    private static let jpCalendar = makeCalendar("Asia/Tokyo")
    private static let krCalendar = makeCalendar("Asia/Seoul")
    private static let twCalendar = makeCalendar("Asia/Taipei")
    private static let inCalendar = makeCalendar("Asia/Kolkata")
    private static let deCalendar = makeCalendar("Europe/Berlin")
    private static let frCalendar = makeCalendar("Europe/Paris")
    private static let ukCalendar = makeCalendar("Europe/London")

    private static func dayString(_ date: Date, calendar: Calendar) -> String {
        let c = calendar.dateComponents([.year, .month, .day], from: date)
        return String(format: "%04d-%02d-%02d", c.year ?? 0, c.month ?? 0, c.day ?? 0)
    }

    private static func minuteString(_ date: Date, calendar: Calendar) -> Int {
        let c = calendar.dateComponents([.hour, .minute], from: date)
        return (c.hour ?? 0) * 60 + (c.minute ?? 0)
    }

    /// 海外市场的本地日历（A 股 / 期货固定走 `ChinaTime`，不在此列）。
    private static func localCalendar(for market: AlertMarket) -> Calendar? {
        switch market {
        case .hk: return hkCalendar
        case .us, .usdx: return nyCalendar
        case .jp: return jpCalendar
        case .kr: return krCalendar
        case .tw: return twCalendar
        case .india: return inCalendar
        case .de: return deCalendar
        case .fr: return frCalendar
        case .uk: return ukCalendar
        case .cn, .futures: return nil
        }
    }

    /// 该市场当地的 `yyyy-MM-dd`
    public static func day(_ date: Date, market: AlertMarket) -> String {
        switch market {
        case .cn, .futures: return ChinaTime.day(date)
        default:
            guard let cal = localCalendar(for: market) else { return ChinaTime.day(date) }
            return dayString(date, calendar: cal)
        }
    }

    /// 该市场当地的当日已过分钟数（0..1439）
    public static func minuteOfDay(_ date: Date, market: AlertMarket) -> Int {
        switch market {
        case .cn, .futures:
            return ChinaTime.minutesOfDay(date)
        default:
            guard let cal = localCalendar(for: market) else { return ChinaTime.minutesOfDay(date) }
            return minuteString(date, calendar: cal)
        }
    }

    /// 该市场当地今天是否交易日（只跳周末；A 股节假日仍由 `DataSources.isTradingDay` 判）。
    ///
    /// 期货：北京时间周一至周五；周六 00:00–06:00 视作周五夜盘延续，仍算交易日。
    /// 美元指数：美东电子盘，周日 18:00 开盘至周五 17:00 收盘，
    ///           周一至周四每日 17:00–20:00 休市。
    public static func isTradingDay(_ date: Date, market: AlertMarket) -> Bool {
        switch market {
        case .cn:
            return !ChinaTime.isWeekend(date)
        case .futures:
            let wd = ChinaTime.weekday(date)
            if (2...6).contains(wd) { return true }
            return wd == 7 && ChinaTime.minutesOfDay(date) < 360
        case .usdx:
            let wd = nyCalendar.component(.weekday, from: date)   // 1=周日 … 7=周六
            let m = minuteString(date, calendar: nyCalendar)
            switch wd {
            case 1: return m >= 1080                   // 周日 18:00 起
            case 2...5: return !(1021...1199).contains(m)   // 周一至周四 17:01–19:59 休市
            case 6: return m <= 1020                   // 周五 17:00 前
            default: return false                      // 周六
            }
        default:
            guard let cal = localCalendar(for: market) else { return false }
            return (2...6).contains(cal.component(.weekday, from: date))
        }
    }

    /// 该市场是否处于可提醒的时段（用于轮询节奏与文案）；不判断节假日。
    public static func isOpen(now: Date = Date(), market: AlertMarket) -> Bool {
        guard isTradingDay(now, market: market) else { return false }
        let m = minuteOfDay(now, market: market)
        switch market {
        case .cn:
            return AlertWindow.inSession(minuteOfDay: m)
        case .futures:
            return true
        default:
            return AlertWindow.anytime.contains(minuteOfDay: m, market: market)
        }
    }
}