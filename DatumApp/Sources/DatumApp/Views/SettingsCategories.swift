import SwiftUI
import DatumCore

/// 设置窗口的**分类**（左分类列表 + 右内容，参照 macOS 系统设置的通行形态）。
///
/// 6 类按三组分（与主窗口侧栏「总览 / 市场 / 策略」同构：分组标题同字号、同缩进）：
///   偏好：通用（菜单栏行情 / 图表 / 启动与调度）· 提醒（系统通知 / 暂停全部提醒 / 已配置提醒）
///   策略：ETF 异动 · 交易与回测（原「费率」）
///   系统：数据与缓存（数据健康 / 历史日K缓存）· 关于
///
/// ⚠ 分类只决定**哪几张卡同时出现**，卡片内容一行不动
///   （`Settings{Replay,Alert,Diag}Section.swift`  / `ScheduleSettingsPage.swift` 等各文件）。
///
/// ## 2026-12-31：7 类 → 6 类（按「偏好 / 策略 / 系统」三组分）
/// · 原「显示」（菜单栏行情 + 图表）与「自动化」（自动调度 + 开机自启）合并为 `.general` 通用，
///   原「自动化」卡片改名「启动与调度」；
/// · 「提醒」页拆成「通知」+「已配置提醒」两张卡（只是分卡，条目一条不少）；
/// · 原「费率」改名「交易与回测」，原「数据」改名「数据与缓存」。
///
/// ⚠ rawValue 是 `@AppStorage("settings.category")` 的持久化键：
///   `general` 是新键，旧值 `dashboard`（显示）/ `schedule`（自动化）由 `resolve(_:)` 映射到
///   `.general`；其余 case 的 rawValue 不变，老用户上次停留的分类不会丢。
/// ⚠ 老用户存过的 `"replay"` / `"params"` / `"tune"` 是坏值 ⇒ 自动回落第一个分类。
enum SettingsCategory: String, CaseIterable, Identifiable {
    case general, alerts, etf, fees, sources, about

    var id: String { rawValue }

    var title: String {
        switch self {
        case .general: return "通用"
        case .alerts:  return "提醒"
        case .etf:     return "ETF 异动"
        case .fees:    return "交易与回测"
        case .sources: return "数据与缓存"
        case .about:   return "关于"
        }
    }

    /// 侧栏定制图标：与主窗口 14 页同一套 24×24 网格 / 1.5 描线 / 17pt 尺寸。
    /// 「ETF 异动」直接复用主窗口同名的 `.etf` 脉冲线。
    var glyph: SidebarGlyph {
        switch self {
        case .general: return .settingsGeneral
        case .alerts:  return .settingsAlerts
        case .etf:     return .etf
        case .fees:    return .settingsFees
        case .sources: return .settingsSources
        case .about:   return .settingsAbout
        }
    }

    /// 读取持久化的分类值：兼容合并前的旧键（`dashboard` 显示 / `schedule` 自动化 → 通用）。
    static func resolve(_ raw: String) -> SettingsCategory {
        switch raw {
        case "dashboard", "schedule": return .general
        default: return SettingsCategory(rawValue: raw) ?? .general
        }
    }
}

/// 设置侧栏分组（与主窗口 `Page.SidebarSection` 同构：标题 + 分类列表）。
struct SettingsCategorySection: Identifiable {
    let title: String
    let categories: [SettingsCategory]
    var id: String { title }
}

extension SettingsCategory {
    /// 侧栏分组：偏好 2 → 策略 2 → 系统 2。声明顺序 = 侧栏顺序。
    static let sidebarSections: [SettingsCategorySection] = [
        SettingsCategorySection(title: "偏好", categories: [.general, .alerts]),
        SettingsCategorySection(title: "策略", categories: [.etf, .fees]),
        SettingsCategorySection(title: "系统", categories: [.sources, .about]),
    ]
}

// MARK: - 分类壳（左列表 + 右内容）

extension SettingsView {

    /// 分类列表（与主窗口共用 `SidebarTab` 与同一套分组标题节奏：32 行高 / 4 行距 /
    /// 分组题 caption medium secondary、leading 12 / top 8 / bottom 4 / 品牌胶囊选中 /
    /// 同一套自绘描线图标，144 定宽）。
    var settingsCategoryList: some View {
        VStack(alignment: .leading, spacing: 0) {
            ForEach(Array(SettingsCategory.sidebarSections.enumerated()), id: \.offset) { idx, section in
                Text(section.title)
                    .font(AppFont.caption.weight(.medium))
                    .foregroundStyle(Tok.labelSecondary)
                    .padding(.leading, Space.s12)
                    .padding(.top, idx == 0 ? 0 : Space.s8)
                    .padding(.bottom, Space.s4)
                VStack(alignment: .leading, spacing: Space.s4) {
                    ForEach(section.categories) { c in
                        SidebarTab(title: c.title, isSelected: c == category,
                                   glyph: c.glyph, rowHeight: 32,
                                   selectionNamespace: settingsSelection) {
                            categoryRaw = c.rawValue
                        }
                    }
                }
            }
            Spacer(minLength: 0)
        }
        // 首行绝对顶 = 42：safe area（标题栏带 ~30）+ 12。与主窗口同一套几何。
        .padding(.top, 12)
        .padding(.leading, 8)
        .padding(.trailing, 4)
        .padding(.bottom, Space.s16)
        .motionAware(Mot.expand, value: category)
    }

    /// 当前分类的卡片（每页 2~3 张）。
    ///
    /// ⚠ **末尾那张卡的外框拉伸吞掉留白**（`.frame(maxHeight:.infinity, alignment:.top)`）——
    ///   沿用原设置页「底卡拉伸」的做法：铺满模式下未消费的高度吸进卡片外框，页面底部不露白。
    ///   ⚠ 试过改成自然高度：Settings scene 打开时布局不收敛（`openSettings` 卡住），已回退。
    ///   卡面（fill + 0.5pt 受光边）只包内容本身，与主窗口同一材质（2026-12-31 起不再关描边）。
    @ViewBuilder
    func settingsPage(_ c: SettingsCategory) -> some View {
        switch c {
        case .general:
            // 菜单栏行情 → 图表 → 启动与调度（原「显示」+「自动化」并入通用）
            menuBarSettingsCard
            ChartSettingsCard()
            ScheduleSettingsPage().frame(maxHeight: .infinity, alignment: .top)
        case .alerts:
            // 通知（授权 + 总闸）与已配置提醒分两张卡，扫描路径更短
            alertsNotifyCard
            alertsRulesCard.frame(maxHeight: .infinity, alignment: .top)
        case .etf:
            // ETF 异动：参数与开关的唯一编辑入口（2026-12-15 从页面右上角「参数」搬来）
            EtfSettingsPage(showAdvanced: $etfShowAdvanced).frame(maxHeight: .infinity, alignment: .top)
        case .fees:
            SettingsFeesPage().frame(maxHeight: .infinity, alignment: .top)
        case .sources:
            combinedDataCard
            replayCard.frame(maxHeight: .infinity, alignment: .top)
        case .about:
            // 关于页不再裸铺在玻璃上：与其他分类一样坐进同一张卡面，垂直居中
            VStack(spacing: 0) {
                Spacer(minLength: 0)
                aboutCard
                Spacer(minLength: 0)
            }
        }
    }
}

// ⚠ 分类切换**刻意不做淡入动效**（与主窗口切页不同）：这一列在 `FitScrollView` 里，
//   而它靠"量内容自然高度"决定"铺满还是滚动" —— 叠一层 transition 会让测量多一个中间态
//   （可能闪一下高度）。分类切换本身就是"换一页"，直切最利落，不值得为此引动效。
