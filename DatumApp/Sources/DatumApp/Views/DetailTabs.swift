import SwiftUI

/// 详情页统一页签栏（个股 / 基金 / 全球标的共用同一套视觉与命中区）。
struct DetailTabBar<Tab: Hashable>: View {
    let tabs: [Tab]
    let selection: Tab
    let title: (Tab) -> String
    let onSelect: (Tab) -> Void

    var body: some View {
        HStack(spacing: 4) {
            ForEach(tabs, id: \.self) { tab in
                Button {
                    onSelect(tab)
                } label: {
                    Text(title(tab))
                        .font(AppFont.micro.weight(selection == tab ? .semibold : .medium))
                        .foregroundStyle(selection == tab ? Tok.onAccent : Tok.labelSecondary)
                        .lineLimit(1)
                        .minimumScaleFactor(0.85)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 8)
                        .background(selection == tab ? Sem.brand : Color.clear,
                                    in: RoundedRectangle(cornerRadius: Radius.sm))
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .help(title(tab))
            }
        }
        .padding(4)
        .background(Tok.chip, in: RoundedRectangle(cornerRadius: Radius.sm))
        .overlay(RoundedRectangle(cornerRadius: Radius.sm).stroke(Tok.hairline, lineWidth: 0.6))
        .frame(maxWidth: .infinity)
    }
}