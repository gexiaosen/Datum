#!/usr/bin/env python3
"""生成 Datum · 定盘 Logo 系统规范板（1600×1200 固定画布 HTML）。

所有标志实例直接复用 build_logo_assets.py 的矢量母版路径，保证与 assets/svg 完全一致。
输出：docs/brand/boards/0X-*.html
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_logo_assets as L  # noqa: E402

OUT = HERE.parent / "boards"
OUT.mkdir(parents=True, exist_ok=True)

FONT_M500 = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/montserrat/montserrat-medium.ttf"
FONT_M600 = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/montserrat/montserrat-semi-bold.ttf"
FONT_M700 = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/montserrat/montserrat-bold.ttf"
FONT_SHS = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/source-han-sans-sc-vf/source-han-sans-sc-vf.otf"
FONT_SERIF = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/source-han-serif-cn/source-han-serif-cn-semi-bold.otf"

APPICON_URL = "https://aka.doubaocdn.com/s/wPYnWZV9xf"
SOCIAL_URL = "https://aka.doubaocdn.com/s/8TnV3SnLnF"

INK = "#000000"
WHITE = "#FFFFFF"
GRAY = "#6E6E73"
LINE = "#E4E4E8"
MIST = "#F4F4F6"

COMMON_CSS = f"""
@font-face{{font-family:'Montserrat';src:url('{FONT_M500}') format('truetype');font-weight:500;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M600}') format('truetype');font-weight:600;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M700}') format('truetype');font-weight:700;font-style:normal;}}
@font-face{{font-family:'Source Han Sans SC VF';src:url('{FONT_SHS}') format('opentype');font-weight:250 900;font-style:normal;}}
@font-face{{font-family:'Source Han Serif CN';src:url('{FONT_SERIF}') format('opentype');font-weight:600;font-style:normal;}}
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{background:#fff;}}
body{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;color:#000;-webkit-font-smoothing:antialiased;font-weight:400;}}
.abs{{position:absolute;}}
.mono{{font-family:'Montserrat',sans-serif;}}
.shs{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;}}
.serif{{font-family:'Source Han Serif CN',serif;}}
.tag{{font-family:'Montserrat',sans-serif;font-weight:600;font-size:15px;letter-spacing:.2em;text-transform:uppercase;color:#000;}}
.hd-r{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;font-weight:500;font-size:16px;letter-spacing:.04em;color:{GRAY};}}
.kicker{{font-family:'Montserrat',sans-serif;font-weight:600;font-size:15px;letter-spacing:.18em;text-transform:uppercase;color:{GRAY};}}
.lead{{font-weight:500;font-size:21px;line-height:1.3;color:#000;}}
.lead .en{{font-family:'Montserrat',sans-serif;font-weight:600;letter-spacing:.02em;color:{GRAY};font-size:17px;margin-left:8px;}}
.cap{{font-weight:400;font-size:17px;line-height:1.62;color:{GRAY};}}
.num{{font-family:'Montserrat',sans-serif;font-weight:500;font-size:16px;color:{GRAY};}}
.panel{{position:absolute;background:#FAFAFB;border:1px solid #ECECEF;}}
svg{{display:block;}}
"""


def header(right):
    return (f'<header class="abs" style="left:72px;top:54px;width:1456px;display:flex;'
            f'justify-content:space-between;align-items:baseline;">'
            f'<span class="tag">DATUM — LOGO SYSTEM</span>'
            f'<span class="hd-r">{right}</span></header>')


def svg_symbol(height, color=INK, extra=""):
    w = height * L.AW / L.AH
    return (f'<svg width="{w:.2f}" height="{height:.2f}" viewBox="56 61 {L.AW} {L.AH}" '
            f'aria-label="Datum 定盘图形标" {extra}><path fill="{color}" d="{L.ARROW_PATH}"/></svg>')


def svg_lockup_h(width, color=INK, extra=""):
    parts, box = L.lockup_horizontal()
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    return (f'<svg width="{width}" height="{width * h / w:.2f}" viewBox="{minx} {miny} {w} {h}" '
            f'aria-label="Datum 定盘" {extra}><g fill="{color}">{"".join(parts)}</g></svg>')


def svg_lockup_s(width, color=INK, extra=""):
    parts, box = L.lockup_stacked()
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    return (f'<svg width="{width}" height="{width * h / w:.2f}" viewBox="{minx} {miny} {w} {h}" '
            f'aria-label="Datum 定盘" {extra}><g fill="{color}">{"".join(parts)}</g></svg>')


def svg_wordmark(width, color=INK, extra=""):
    parts, box = L.wordmark()
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    return (f'<svg width="{width}" height="{width * h / w:.2f}" viewBox="{minx} {miny} {w} {h}" '
            f'aria-label="Datum 定盘" {extra}><g fill="{color}">{"".join(parts)}</g></svg>')


def svg_en_only(height, color=INK):
    d, box, w = L.text_block(L.FONT_EN, "Datum", 100, L.EN_TRACK)
    minx, miny, maxx, maxy = box
    scale = height / (maxy - miny)
    return (f'<svg width="{w * scale:.2f}" height="{height:.2f}" '
            f'viewBox="{minx} {miny} {w} {maxy - miny}"><path fill="{color}" d="{d}"/></svg>')


def svg_zh_only(height, color=INK, tracking=0.0):
    d, box, w = L.text_block(L.FONT_ZH, "定盘", 100, tracking)
    minx, miny, maxx, maxy = box
    scale = height / (maxy - miny)
    return (f'<svg width="{w * scale:.2f}" height="{height:.2f}" '
            f'viewBox="{minx} {miny} {w} {maxy - miny}"><path fill="{color}" d="{d}"/></svg>')


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-canvas-width="1600" data-canvas-height="1200" style="width:1600px;height:1200px;">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<style>{COMMON_CSS}</style>
</head>
<body style="width:1600px;height:1200px;">
<main data-canvas-root style="width:1600px;height:1200px;position:relative;display:flex;flex-direction:column;background:#fff;">
<div style="position:relative;width:1600px;height:1168px;flex:none;">
{body}
</div>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</main>
</body>
</html>
"""


# ────────────────────────────── 01 主标 ──────────────────────────────
def board_01():
    body = f"""
{header('01 / 主标')}
<div class="abs" style="left:350px;top:486px;width:900px;">{svg_lockup_h(900)}</div>
<div class="abs" style="left:0;top:694px;width:1600px;text-align:center;font-family:'Source Han Sans SC VF';font-weight:400;font-size:28px;letter-spacing:.16em;color:{GRAY};">市场观察与 ETF 轮动工作台</div>
<div class="abs" style="left:72px;top:1022px;width:1456px;display:grid;grid-template-columns:1.02fr 1.5fr 1.12fr;column-gap:48px;">
  <div><div class="kicker">MARK&nbsp;&nbsp;<span style="font-family:'Source Han Sans SC VF';letter-spacing:.08em;font-size:15px;">图形标</span></div><div class="lead" style="margin-top:12px;font-size:20px;">定盘箭头 · 24 点封闭轮廓</div></div>
  <div><div class="kicker">WORDMARK&nbsp;&nbsp;<span style="font-family:'Source Han Sans SC VF';letter-spacing:.08em;font-size:15px;">字标</span></div><div class="lead" style="margin-top:12px;font-size:20px;">Montserrat Bold · 思源宋体 SemiBold</div></div>
  <div><div class="kicker">COLOR&nbsp;&nbsp;<span style="font-family:'Source Han Sans SC VF';letter-spacing:.08em;font-size:15px;">标准色</span></div><div class="lead" style="margin-top:12px;font-size:20px;">墨黑 #000000 · 纸白 #FFFFFF</div></div>
</div>
"""
    return page("Datum 定盘 · 01 主标", body)


# ────────────────────────────── 02 图形标 ──────────────────────────────
def board_02():
    # 左侧大图尺寸标注
    ah = 360.0
    aw = ah * L.AW / L.AH
    ax, ay = 203.0, 236.0
    dim_right = ax + aw + 34
    dim_top = ay - 34
    body = f"""
{header('02 / 图形标')}
<div class="abs" style="left:{ax:.1f}px;top:{ay:.1f}px;">{svg_symbol(ah)}</div>
<!-- 尺寸标注：H -->
<div class="abs" style="left:{dim_right:.1f}px;top:{ay:.1f}px;width:1px;height:{ah}px;background:#CFCFD6;"></div>
<div class="abs" style="left:{dim_right-6:.1f}px;top:{ay:.1f}px;width:13px;height:1px;background:#CFCFD6;"></div>
<div class="abs" style="left:{dim_right-6:.1f}px;top:{ay+ah:.1f}px;width:13px;height:1px;background:#CFCFD6;"></div>
<div class="abs num" style="left:{dim_right+14:.1f}px;top:{ay+ah/2-12:.1f}px;">H</div>
<!-- 尺寸标注：1.06 H -->
<div class="abs" style="left:{ax:.1f}px;top:{dim_top:.1f}px;width:{aw:.1f}px;height:1px;background:#CFCFD6;"></div>
<div class="abs" style="left:{ax:.1f}px;top:{dim_top-6:.1f}px;width:1px;height:13px;background:#CFCFD6;"></div>
<div class="abs" style="left:{ax+aw:.1f}px;top:{dim_top-6:.1f}px;width:1px;height:13px;background:#CFCFD6;"></div>
<div class="abs num" style="left:{ax+aw/2-26:.1f}px;top:{dim_top-30:.1f}px;">1.06 H</div>

<div class="abs" style="left:122px;top:664px;width:560px;">
  <div class="lead" style="font-size:26px;">定盘箭头</div>
  <div class="cap" style="margin-top:14px;font-size:19px;line-height:1.7;">分时走势两折上扬，收为朝右上方的箭头。<br>沿用确认版 App 图标（2026-12-26）的 24 点轮廓，<br>平涂为纯黑矢量；原轻拟物阴影只保留在 App 图标中。</div>
  <div class="num" style="margin-top:26px;font-size:16px;">外接框 1.06 : 1 · 24 点 · 无描边 · 无渐变</div>
</div>

<!-- 右侧：构成 -->
<div class="abs" style="left:808px;top:116px;width:720px;">
  <div class="kicker">ANATOMY — 构成</div>
  <div style="margin-top:30px;display:flex;align-items:center;gap:30px;height:56px;">
    {svg_symbol(46)}
    <div><div class="lead">图形标</div><div class="cap" style="margin-top:2px;">定盘箭头 · 24 点封闭轮廓</div></div>
  </div>
  <div style="margin-top:26px;display:flex;align-items:center;gap:30px;height:56px;">
    <div style="width:56px;display:flex;justify-content:center;">{svg_en_only(34)}</div>
    <div><div class="lead">英文字标<span style="font-family:'Source Han Sans SC VF';font-size:16px;font-weight:400;color:{GRAY};margin-left:10px;">Montserrat Bold · 字距 −0.026 em</span></div></div>
  </div>
  <div style="margin-top:26px;display:flex;align-items:center;gap:30px;height:56px;">
    <div style="width:56px;display:flex;justify-content:center;">{svg_zh_only(34, tracking=L.ZH_TRACK)}</div>
    <div><div class="lead">中文名<span style="font-family:'Source Han Sans SC VF';font-size:16px;font-weight:400;color:{GRAY};margin-left:10px;">思源宋体 SemiBold · 字距 +0.09 em</span></div></div>
  </div>
</div>

<!-- 右侧：安全区 -->
<div class="abs" style="left:808px;top:474px;width:720px;">
  <div class="kicker">CLEAR SPACE — 安全区</div>
  <div style="margin-top:24px;display:flex;align-items:center;gap:36px;">
    <div style="position:relative;width:349px;height:98px;border:1px dashed #BDBDC6;">
      <div style="position:absolute;left:0;top:0;bottom:0;width:24.4px;border-right:1px dashed #BDBDC6;"></div>
      <div style="position:absolute;left:0;top:0;right:0;height:24.4px;border-bottom:1px dashed #BDBDC6;"></div>
      <span class="num" style="position:absolute;left:5px;top:35px;">x</span>
      <span class="num" style="position:absolute;left:4px;top:2px;">x</span>
      <div style="position:absolute;left:24.4px;top:24.4px;">{svg_lockup_h(300)}</div>
    </div>
    <div class="cap" style="width:290px;font-size:18px;line-height:1.75;">x = 图形标高度 ÷ 2<br>主标四周净空不小于 x，<br>不与其他图形、文字或边线相接。</div>
  </div>
</div>

<!-- 右侧：最小尺寸 -->
<div class="abs" style="left:808px;top:792px;width:720px;">
  <div class="kicker">MINIMUM SIZE — 最小尺寸</div>
  <div style="margin-top:34px;display:flex;align-items:flex-end;gap:46px;height:52px;">
    <div style="text-align:center;"><div style="height:48px;display:flex;align-items:flex-end;">{svg_symbol(16)}</div><div class="num" style="margin-top:10px;">16 px</div></div>
    <div style="text-align:center;"><div style="height:48px;display:flex;align-items:flex-end;">{svg_symbol(24)}</div><div class="num" style="margin-top:10px;">24 px</div></div>
    <div style="text-align:center;"><div style="height:48px;display:flex;align-items:flex-end;">{svg_symbol(32)}</div><div class="num" style="margin-top:10px;">32 px</div></div>
    <div style="text-align:center;"><div style="height:48px;display:flex;align-items:flex-end;">{svg_symbol(48)}</div><div class="num" style="margin-top:10px;">48 px</div></div>
  </div>
  <div class="cap" style="margin-top:30px;font-size:18px;line-height:1.75;">屏幕最小尺寸：图形标 16 px；横向主标宽 240 px；竖向组合宽 140 px。<br>低于最小尺寸时只使用图形标。</div>
</div>
"""
    return page("Datum 定盘 · 02 图形标", body)


# ────────────────────────────── 03 组合与变体 ──────────────────────────────
def board_03():
    body = f"""
{header('03 / 组合与变体')}

<!-- Row 1 -->
<div class="panel" style="left:72px;top:112px;width:728px;height:344px;display:flex;align-items:center;justify-content:center;">{svg_lockup_h(560)}</div>
<div class="abs" style="left:72px;top:472px;width:728px;">
  <div class="lead">横向主标<span class="en">PRIMARY</span></div>
  <div class="cap" style="margin-top:4px;">页眉、侧栏与文档抬头的默认组合，优先使用。</div>
</div>

<div class="panel" style="left:828px;top:112px;width:700px;height:344px;display:flex;align-items:center;justify-content:center;">{svg_lockup_s(212)}</div>
<div class="abs" style="left:828px;top:472px;width:700px;">
  <div class="lead">竖向组合<span class="en">STACKED</span></div>
  <div class="cap" style="margin-top:4px;">方形版面、窄栏与启动画面。</div>
</div>

<!-- Row 2 -->
<div class="abs" style="left:72px;top:566px;width:460px;height:250px;background:#000;display:flex;align-items:center;justify-content:center;">{svg_lockup_h(360, WHITE)}</div>
<div class="abs" style="left:72px;top:832px;width:460px;">
  <div class="lead">反白版<span class="en">REVERSE</span></div>
  <div class="cap" style="margin-top:4px;">纯黑底或深色影像上，使用纸白单色。</div>
</div>

<div class="panel" style="left:560px;top:566px;width:460px;height:250px;display:flex;align-items:center;justify-content:center;">{svg_wordmark(360)}</div>
<div class="abs" style="left:560px;top:832px;width:460px;">
  <div class="lead">字标<span class="en">WORDMARK</span></div>
  <div class="cap" style="margin-top:4px;">无图形位或极窄抬头时的紧凑露出。</div>
</div>

<div class="panel" style="left:1048px;top:566px;width:480px;height:250px;display:flex;align-items:center;justify-content:center;">{svg_symbol(108)}</div>
<div class="abs" style="left:1048px;top:832px;width:480px;">
  <div class="lead">图形标<span class="en">SYMBOL</span></div>
  <div class="cap" style="margin-top:4px;">头像、角标与受限空间，不替代含名称主标。</div>
</div>

<!-- Row 3 -->
<div class="panel" style="left:72px;top:922px;width:460px;height:140px;display:flex;align-items:center;justify-content:center;">
  <div style="width:96px;height:96px;border-radius:20.25px;background:#fff;box-shadow:0 0 0 1px {LINE};position:relative;">
    <img src="{APPICON_URL}" alt="Datum 定盘 App 图标" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;border-radius:20.25px;">
  </div>
</div>
<div class="abs" style="left:72px;top:1074px;width:460px;">
  <div class="lead" style="font-size:19px;">App 图标<span class="en">TILE</span></div>
  <div class="cap" style="margin-top:2px;font-size:16px;">确认版轻拟物图标，仅用于桌面与 Dock。</div>
</div>

<div class="panel" style="left:560px;top:922px;width:968px;height:140px;display:flex;align-items:center;gap:44px;padding-left:52px;">
  <div style="text-align:center;"><div style="height:52px;display:flex;align-items:flex-end;">{svg_symbol(16)}</div><div class="num" style="margin-top:8px;font-size:16px;">16</div></div>
  <div style="text-align:center;"><div style="height:52px;display:flex;align-items:flex-end;">{svg_symbol(24)}</div><div class="num" style="margin-top:8px;font-size:16px;">24</div></div>
  <div style="text-align:center;"><div style="height:52px;display:flex;align-items:flex-end;">{svg_symbol(32)}</div><div class="num" style="margin-top:8px;font-size:16px;">32</div></div>
  <div style="text-align:center;"><div style="height:52px;display:flex;align-items:flex-end;">{svg_symbol(48)}</div><div class="num" style="margin-top:8px;font-size:16px;">48</div></div>
  <div style="width:1px;height:74px;background:{LINE};"></div>
  <div style="display:flex;align-items:center;height:52px;">{svg_lockup_h(240)}</div>
  <div class="num" style="font-size:16px;">最小宽度 240</div>
</div>
<div class="abs" style="left:560px;top:1074px;width:968px;">
  <div class="lead" style="font-size:19px;">小尺寸<span class="en">SMALL SIZES</span></div>
  <div class="cap" style="margin-top:2px;font-size:16px;">图形标 16 px 起仍保持两折上扬的轮廓；主标低于 240 px 宽时改用图形标。</div>
</div>
"""
    return page("Datum 定盘 · 03 组合与变体", body)


# ────────────────────────────── 04 使用规范 ──────────────────────────────
def board_04():
    def misuse_box(x, y, inner, label):
        return f"""
<div class="abs" style="left:{x}px;top:{y}px;width:350px;height:174px;background:{MIST};display:flex;align-items:center;justify-content:center;">{inner}</div>
<div class="abs" style="left:{x}px;top:{y + 186}px;width:350px;font-size:16px;color:{GRAY};line-height:1.4;"><span style="font-family:'Montserrat';font-weight:600;color:#9A9AA2;margin-right:8px;">×</span>{label}</div>"""

    replace_sample = (
        '<div style="display:flex;align-items:baseline;gap:12px;">'
        f'<div style="display:flex;align-items:center;">{svg_symbol(40)}</div>'
        '<span class="mono" style="font-weight:700;font-size:46px;letter-spacing:-.7px;">Datum</span>'
        '<span class="shs" style="font-weight:500;font-size:26px;letter-spacing:.1em;">定盘</span></div>'
    )
    boxes = f"""
{misuse_box(800, 150, f'<div style="width:240px;height:74px;">{svg_lockup_h(160, extra='preserveAspectRatio="none" style="width:240px;height:74px;"')}</div>', '不拉伸、压缩或变形')}
{misuse_box(1178, 150, svg_lockup_h(240, '#3B6BFF'), '不改用标准色以外的颜色')}
{misuse_box(800, 388, f'<div style="filter:drop-shadow(0 7px 6px rgba(0,0,0,.55));">{svg_lockup_h(240)}</div>', '不加投影、描边或发光')}
{misuse_box(1178, 388, f'<div style="transform:rotate(-11deg);">{svg_lockup_h(240)}</div>', '不旋转、倾斜或弯折')}
{misuse_box(800, 626, f'<div style="display:flex;align-items:flex-start;gap:30px;">{svg_symbol(42)}{svg_lockup_h(190)}</div>', '不拆改组合间距与比例')}
{misuse_box(1178, 626, replace_sample, '不替换字标字体')}
"""
    body = f"""
{header('04 / 使用规范')}

<!-- 色彩 -->
<div class="abs" style="left:72px;top:116px;width:660px;">
  <div class="kicker">COLOR — 标准色</div>
  <div style="display:flex;gap:24px;margin-top:26px;">
    <div style="width:300px;">
      <div style="width:300px;height:150px;background:#000;"></div>
      <div class="lead" style="margin-top:12px;">墨黑 <span class="en">INK</span></div>
      <div class="num" style="margin-top:2px;">#000000 · 标志与主字</div>
    </div>
    <div style="width:300px;">
      <div style="width:300px;height:150px;background:#fff;border:1px solid {LINE};"></div>
      <div class="lead" style="margin-top:12px;">纸白 <span class="en">PAPER</span></div>
      <div class="num" style="margin-top:2px;">#FFFFFF · 底色与反白</div>
    </div>
  </div>
  <div style="display:flex;gap:24px;margin-top:26px;align-items:center;">
    <div style="display:flex;align-items:center;gap:12px;"><span style="width:28px;height:28px;background:{MIST};border:1px solid {LINE};display:inline-block;"></span><span class="num" style="font-size:17px;color:#000;">雾灰 #F4F4F6</span></div>
    <div style="display:flex;align-items:center;gap:12px;"><span style="width:28px;height:28px;background:{GRAY};display:inline-block;"></span><span class="num" style="font-size:17px;color:#000;">石墨 #6E6E73</span></div>
    <span class="cap" style="font-size:16px;">仅用于界面与说明文字，不进入标志</span>
  </div>
</div>

<!-- 字体 -->
<div class="abs" style="left:72px;top:510px;width:660px;">
  <div class="kicker">TYPE — 字体</div>
  <div style="margin-top:24px;display:flex;align-items:center;gap:28px;height:76px;">
    <div class="mono" style="font-weight:700;font-size:58px;letter-spacing:-1.5px;width:250px;">Datum</div>
    <div><div class="lead" style="font-size:19px;">英文字标</div><div class="cap" style="margin-top:2px;font-size:16px;">Montserrat Bold · OFL</div></div>
  </div>
  <div style="margin-top:20px;display:flex;align-items:center;gap:28px;height:76px;">
    <div style="font-family:'Source Han Serif CN';font-weight:600;font-size:56px;letter-spacing:4px;width:250px;">定盘</div>
    <div><div class="lead" style="font-size:19px;">中文名</div><div class="cap" style="margin-top:2px;font-size:16px;">思源宋体 SemiBold · OFL</div></div>
  </div>
  <div style="margin-top:20px;display:flex;align-items:center;gap:28px;height:56px;">
    <div style="font-family:'Source Han Sans SC VF';font-weight:500;font-size:24px;letter-spacing:.06em;width:250px;">市场观察与轮动</div>
    <div><div class="lead" style="font-size:19px;">说明文字</div><div class="cap" style="margin-top:2px;font-size:16px;">思源黑体 / PingFang SC</div></div>
  </div>
</div>

<!-- 底色适配 -->
<div class="abs" style="left:72px;top:846px;width:660px;">
  <div class="kicker">BACKGROUND — 底色适配</div>
  <div style="display:flex;gap:24px;margin-top:24px;">
    <div style="width:204px;">
      <div style="width:204px;height:112px;background:#fff;border:1px solid {LINE};display:flex;align-items:center;justify-content:center;">{svg_lockup_h(150)}</div>
      <div class="num" style="margin-top:12px;font-size:16px;color:#000;">纸白底 · 墨黑标</div>
    </div>
    <div style="width:204px;">
      <div style="width:204px;height:112px;background:#000;display:flex;align-items:center;justify-content:center;">{svg_lockup_h(150, WHITE)}</div>
      <div class="num" style="margin-top:12px;font-size:16px;color:#000;">墨黑底 · 纸白标</div>
    </div>
    <div style="width:204px;">
      <div style="width:204px;height:112px;background:{MIST};display:flex;align-items:center;justify-content:center;">{svg_lockup_h(150)}</div>
      <div class="num" style="margin-top:12px;font-size:16px;color:#000;">雾灰底 · 墨黑标</div>
    </div>
  </div>
  <div class="cap" style="margin-top:18px;font-size:16px;">图片与深色界面上只用纯黑或纯白单色，避开细节密集处。</div>
</div>

<!-- 禁用 -->
<div class="abs" style="left:800px;top:116px;width:720px;">
  <div class="kicker">MISUSE — 禁用示例</div>
</div>
{boxes}
<div class="abs" style="left:800px;top:884px;width:728px;">
  <div class="kicker">RULES — 使用要点</div>
  <div class="cap" style="margin-top:18px;font-size:18px;line-height:1.85;">
    标准标志只用墨黑或纸白单色，不混色、不加特效。<br>
    四周保留不小于 ½ 图形标高度的净空；最小尺寸与组合切换见 02、03 页。<br>
    轻拟物阴影只属于 App 图标，平面场景一律使用平涂母版。
  </div>
</div>
"""
    return page("Datum 定盘 · 04 使用规范", body)


# ────────────────────────────── 05 应用 ──────────────────────────────
def board_05():
    body = f"""
{header('05 / 应用')}

<!-- App 图标场景 -->
<div class="abs" style="left:72px;top:112px;width:760px;height:620px;background:linear-gradient(160deg,#F8F8FA 0%,#ECECEF 100%);display:flex;align-items:center;justify-content:center;">
  <img src="{APPICON_URL}" alt="Datum 定盘 App 图标" style="width:330px;height:330px;object-fit:contain;">
</div>
<div class="abs" style="left:72px;top:752px;width:760px;">
  <div class="lead">App 图标<span class="en">APP ICON</span></div>
  <div class="cap" style="margin-top:4px;">确认版轻拟物图标：白卡、纯黑箭头、柔和投影；平面标志不沿用阴影。</div>
</div>

<!-- 深色反白 -->
<div class="abs" style="left:864px;top:112px;width:664px;height:240px;background:#000;display:flex;align-items:center;justify-content:center;">
  {svg_lockup_h(430, WHITE)}
</div>
<div class="abs" style="left:864px;top:364px;width:664px;">
  <div class="lead" style="font-size:19px;">深色背景<span class="en">REVERSE</span></div>
</div>

<!-- 侧栏抬头 -->
<div class="abs" style="left:864px;top:430px;width:664px;height:302px;background:#fff;border:1px solid {LINE};">
  <div style="position:absolute;left:0;top:0;bottom:0;width:206px;background:#F6F6F8;border-right:1px solid {LINE};">
    <div style="position:absolute;left:20px;top:22px;">{svg_lockup_h(166)}</div>
    <div style="position:absolute;left:20px;top:74px;font-size:16px;color:{GRAY};line-height:32px;">看板<br>自选<br>指数行情</div>
    <div style="position:absolute;left:12px;top:176px;width:182px;height:34px;background:#fff;border-radius:8px;display:flex;align-items:center;padding-left:16px;font-size:16px;font-weight:500;color:#000;">ETF 轮动</div>
    <div style="position:absolute;left:20px;top:218px;font-size:16px;color:{GRAY};line-height:32px;">ETF 异动</div>
  </div>
  <div style="position:absolute;left:238px;top:26px;font-size:22px;font-weight:500;">ETF 轮动</div>
  <div style="position:absolute;left:238px;top:72px;width:150px;height:10px;background:{MIST};"></div>
  <div style="position:absolute;left:238px;top:96px;width:360px;height:10px;background:{MIST};"></div>
  <div style="position:absolute;left:238px;top:120px;width:290px;height:10px;background:{MIST};"></div>
  <div style="position:absolute;left:238px;top:168px;width:390px;height:96px;background:#FAFAFB;border:1px solid #EFEFF2;"></div>
</div>
<div class="abs" style="left:864px;top:742px;width:664px;">
  <div class="lead" style="font-size:19px;">界面抬头<span class="en">SIDEBAR</span></div>
  <div class="cap" style="margin-top:4px;font-size:16px;">侧栏顶部用横向主标；界面正文沿用思源黑体。</div>
</div>

<!-- 社交预览 -->
<div class="abs" style="left:72px;top:844px;width:600px;">
  <div class="kicker">SOCIAL PREVIEW — 社交预览</div>
  <img src="{SOCIAL_URL}" alt="Datum 定盘社交预览" style="margin-top:18px;width:600px;height:250px;object-fit:cover;object-position:left center;border:1px solid {LINE};">
</div>

<!-- 小尺寸 -->
<div class="abs" style="left:744px;top:844px;width:784px;">
  <div class="kicker">SMALL SIZES — 小尺寸</div>
  <div style="margin-top:24px;display:flex;align-items:flex-end;gap:34px;">
    <div style="text-align:center;"><div style="height:56px;display:flex;align-items:flex-end;">{svg_symbol(16)}</div><div class="num" style="margin-top:10px;">16 px</div></div>
    <div style="text-align:center;"><div style="height:56px;display:flex;align-items:flex-end;">{svg_symbol(24)}</div><div class="num" style="margin-top:10px;">24 px</div></div>
    <div style="text-align:center;"><div style="height:56px;display:flex;align-items:flex-end;">{svg_symbol(32)}</div><div class="num" style="margin-top:10px;">32 px</div></div>
    <div style="text-align:center;"><div style="height:56px;display:flex;align-items:flex-end;">{svg_symbol(48)}</div><div class="num" style="margin-top:10px;">48 px</div></div>
    <div style="text-align:center;"><div style="height:56px;display:flex;align-items:flex-end;">
      <div style="width:56px;height:56px;border-radius:11.8px;background:#fff;box-shadow:0 0 0 1px {LINE};position:relative;">
        <img src="{APPICON_URL}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;">
      </div>
    </div><div class="num" style="margin-top:10px;">56 px 图标</div></div>
  </div>
  <div class="cap" style="margin-top:28px;font-size:17px;line-height:1.75;">图形标在 16–48 px 保持清晰的两折上扬轮廓；<br>工具栏与角标只使用图形标，不放完整主标。</div>
</div>
"""
    return page("Datum 定盘 · 05 应用", body)


def main():
    jobs = {
        "01-主标.html": board_01(),
        "02-图形标.html": board_02(),
        "03-组合与变体.html": board_03(),
        "04-使用规范.html": board_04(),
        "05-应用.html": board_05(),
    }
    for name, html in jobs.items():
        (OUT / name).write_text(html, encoding="utf-8")
        print("wrote", name, len(html))


if __name__ == "__main__":
    main()