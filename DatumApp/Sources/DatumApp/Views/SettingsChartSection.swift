import SwiftUI
import DatumCore

/// 设置 › 通用 › 图表：详情页 K 线 / 分时下方的副图显示成交量还是成交额。
struct ChartSettingsCard: View {

    @AppStorage(ChartSubPlot.defaultsKey) private var subPlotRaw = ChartSubPlot.volume.rawValue

    var body: some View {
        Card("图表") {
            HStack(spacing: Space.s12) {
                Text("副图")
                    .font(AppFont.body)
                // 与主窗口同一套玻璃分段控件（品牌胶囊选中），不再用系统灰蓝 segmented
                Spacer(minLength: Space.s8)
                GlassSegmented(selection: $subPlotRaw,
                               options: ChartSubPlot.allCases.map { ($0.rawValue, $0.title) })
                    .fixedSize()
            }
        }
    }
}
