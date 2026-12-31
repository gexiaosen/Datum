import SwiftUI
import DatumCore

// MARK: - 设置 › 通用 › 菜单栏行情
//
// 原「极简常驻悬浮条」已删除：展示能力整体迁到 macOS 菜单栏。
// 这里配置「显示什么 / 轮播谁 / 多久换一只 / 是否固定」，菜单栏标签实时预览。

extension SettingsView {

    var menuBarSettingsCard: some View {
        let prefs = MenuBarPrefs.shared
        let rotation = MenuBarRotation.shared
        return Card("菜单栏行情") {
            VStack(alignment: .leading, spacing: Space.s12) {
                HStack(spacing: Space.s12) {
                    Text("显示菜单栏行情")
                        .font(AppFont.body)
                    Spacer(minLength: Space.s8)
                    Toggle("", isOn: Binding(
                        get: { prefs.enabled },
                        set: { prefs.enabled = $0 }))
                        .labelsHidden()
                        .toggleStyle(.switch)
                }

                Divider()

                settingRow("轮播来源") {
                    GlassSegmented(selection: Binding(
                        get: { prefs.source },
                        set: { prefs.source = $0 }),
                        options: MenuBarSource.allCases.map { ($0, $0.title) })
                        .fixedSize()
                }

                settingRow("轮播间隔") {
                    GlassSegmented(selection: Binding(
                        get: { prefs.interval },
                        set: { prefs.interval = $0 }),
                        options: MenuBarPrefs.intervalOptions.map { ($0, "\(Int($0)) 秒") })
                        .fixedSize()
                        .disabled(prefs.isPinned || !prefs.enabled)
                }

                settingRow("固定显示") {
                    Picker("", selection: Binding(
                        get: { rotation.pinnedItem != nil ? prefs.pinnedID : "" },
                        set: { prefs.pinnedID = $0 })) {
                        Text("不固定（轮播）").tag("")
                        Section("自选 / 持仓") {
                            ForEach(rotation.watchOptions) { item in
                                Text("\(item.name)  \(item.code)").tag(item.id)
                            }
                        }
                        Section("看板指数") {
                            ForEach(rotation.indexOptions) { item in
                                Text("\(item.name)  \(item.code)").tag(item.id)
                            }
                        }
                    }
                    .labelsHidden()
                    .pickerStyle(.menu)
                    .frame(width: 230)
                    .disabled(!prefs.enabled)
                }

                Divider()

                VStack(alignment: .leading, spacing: Space.s8) {
                    Text("显示内容")
                        .font(AppFont.caption.weight(.semibold))
                        .foregroundStyle(.secondary)
                    LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: Space.s8), count: 3),
                              spacing: Space.s8) {
                        ForEach(MenuBarField.allCases) { field in
                            menuFieldTile(prefs, field: field)
                        }
                    }
                }

                // 实时预览：直接反映当前菜单栏将显示的文字（固定显示时停在同一只）
                HStack(spacing: Space.s8) {
                    Text("预览")
                        .font(AppFont.caption)
                        .foregroundStyle(.secondary)
                    Text(previewText(prefs: prefs, rotation: rotation))
                        .font(AppFont.bodySmall.monospacedDigit())
                        .foregroundStyle(Tok.label)
                        .lineLimit(1)
                        .truncationMode(.tail)
                    Spacer(minLength: 0)
                }
                .padding(.horizontal, Space.s12)
                .padding(.vertical, Space.s8)
                .background(RoundedRectangle(cornerRadius: Radius.sm, style: .continuous).fill(Tok.sunken))
            }
        }
    }

    private func settingRow<Content: View>(_ title: String,
                                           @ViewBuilder content: () -> Content) -> some View {
        HStack(spacing: Space.s12) {
            Text(title)
                .font(AppFont.body)
            Spacer(minLength: Space.s8)
            content()
        }
    }

    private func menuFieldTile(_ prefs: MenuBarPrefs, field: MenuBarField) -> some View {
        let selected = prefs.fields.contains(field)
        let shape = RoundedRectangle(cornerRadius: Radius.sm, style: .continuous)
        return Button {
            if !prefs.toggle(field) {
                ToastCenter.shared.show("至少保留一个显示字段", style: .warning)
            }
        } label: {
            HStack(spacing: Space.s8) {
                Image(systemName: selected ? "checkmark.circle.fill" : "circle")
                    .font(AppFont.glyph(12))
                    .foregroundStyle(selected ? Sem.brand : Tok.dim)
                Text(field.title)
                    .font(AppFont.bodySmall)
                    .foregroundStyle(Tok.label)
                    .lineLimit(1)
                Spacer(minLength: 0)
            }
            .padding(.horizontal, Space.s12)
            .frame(height: 32)
            // 与主窗口可选磁贴同一套选中态：品牌淡底 + 10% 描边（不是裸 Tok.row + 实线蓝框）
            .background(shape.fill(selected ? Tok.tint(Sem.brand, .block) : Tok.row))
            .overlay(shape.strokeBorder(selected ? Tok.tint(Sem.brand, .chip) : Tok.stroke,
                                        lineWidth: selected ? 1 : 0.5))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(selected ? "点击隐藏「\(field.title)」" : "点击在菜单栏显示「\(field.title)」")
    }

    private func previewText(prefs: MenuBarPrefs, rotation: MenuBarRotation) -> String {
        guard prefs.enabled else { return "已关闭（仅显示铜钱图标）" }
        guard let item = rotation.currentItem else { return "暂无可展示的标的" }
        return rotation.text(for: item, fields: prefs.fields)
    }
}