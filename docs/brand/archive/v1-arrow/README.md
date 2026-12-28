# Datum · 定盘 — Logo 系统

- 品牌：**Datum**（英文）· **定盘**（中文）——市场观察与 ETF 轮动工作台
- 方向：极简克制；只使用纯黑与纯白两种标准色
- 日期：2026-12-28
- 规范板（1600×1200 ×5，画布 HTML）：`boards/01-主标.html` … `boards/05-应用.html`
  - 对应完整预览图：`boards/preview/*.png`

## 母版来源

- **图形标「定盘箭头」**：沿用 2026-12-26 确认版 App 图标的箭头 24 点封闭轮廓（`DatumApp/Tools/gen_app_icon.swift`），平涂为纯黑矢量；App 图标保留轻拟物渐变与阴影，不进入平面 Logo。
- **英文字标**：Montserrat Bold（OFL），字距 −0.026 em。
- **中文名**：思源宋体 SemiBold（OFL），字距 +0.09 em。
- 两份字体文件存于 `fonts/`；标志 SVG 内的文字已全部转为路径，不依赖字体文件。

## 标志系统

| 成员 | 文件（svg） | 用途 |
| --- | --- | --- |
| 横向主标 | `datum-lockup-horizontal.svg` / `-white.svg` | 页眉、侧栏、文档抬头，默认对外露出 |
| 竖向组合 | `datum-lockup-stacked.svg` / `-white.svg` | 方形版面、窄栏、启动画面 |
| 字标 | `datum-wordmark.svg` / `-white.svg` | 无图形位或极窄抬头 |
| 图形标 | `datum-symbol.svg` / `-white.svg` | 头像、角标、受限空间 |
| App 图标底板 | `datum-tile.svg` | 圆角白卡 + 纯黑箭头（卡形 206/256、圆角 54/256 同确认版） |

- 标准色：墨黑 `#000000`、纸白 `#FFFFFF`；雾灰 `#F4F4F6`、石墨 `#6E6E73` 只用于界面与辅助文字。
- 安全区：`x = 图形标高度 ÷ 2`，主标四周净空 ≥ x。
- 最小尺寸（屏幕）：图形标 16 px；横向主标宽 240 px；竖向组合宽 140 px；低于最小值只用图形标。
- 禁例：拉伸变形、换色、加投影描边发光、旋转倾斜、拆改间距比例、替换字标字体。

## 资产

- `assets/svg/`：纯路径矢量母版（9 个）
- `assets/png/`：透明底 PNG 导出（7 个，1024–2048 px）
- `tools/build_logo_assets.py`：由母版参数生成 `assets/svg/`
- `tools/build_boards.py`：生成五块规范板 HTML
- `tools/export_logo_png.py`：导出透明 PNG

## 说明与边界

- 箭头轮廓为封闭多边形，未做机械圆角或网格重绘；标志形态与 App 图标一致。
- 字体均为 SIL Open Font License，可商用；未做商标近似检索，不声称可注册。
- 规范板文字为原生 DOM 文本，标志实例为矢量路径；修改母版参数后重新运行两个脚本即可同步资产与规范板。