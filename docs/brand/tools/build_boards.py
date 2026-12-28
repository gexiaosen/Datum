#!/usr/bin/env python3
"""生成 Datum · 定盘 Logo 系统规范板（v3 · 方孔盘 / 双郭，1600×1200 固定画布 HTML）。

标准色仅两色：朱砂 #B33A2B、纸白 #F6F1E7。所有标志实例直接复用
build_logo_assets.py 的矢量母版标记，保证与 assets/svg 一致。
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

CIN = L.CINNABAR
PAPER = L.PAPER
CIN_78 = "rgba(179,58,43,.78)"
CIN_68 = "rgba(179,58,43,.68)"
CIN_56 = "rgba(179,58,43,.56)"
CIN_40 = "rgba(179,58,43,.40)"
CIN_26 = "rgba(179,58,43,.26)"
CIN_18 = "rgba(179,58,43,.18)"
CIN_10 = "rgba(179,58,43,.10)"
CIN_06 = "rgba(179,58,43,.06)"
CIN_04 = "rgba(179,58,43,.04)"
PAPER_82 = "rgba(246,241,231,.82)"
PAPER_72 = "rgba(246,241,231,.72)"
PAPER_58 = "rgba(246,241,231,.58)"
PAPER_42 = "rgba(246,241,231,.42)"
PAPER_20 = "rgba(246,241,231,.20)"

COMMON_CSS = f"""
@font-face{{font-family:'Montserrat';src:url('{FONT_M500}') format('truetype');font-weight:500;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M600}') format('truetype');font-weight:600;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M700}') format('truetype');font-weight:700;font-style:normal;}}
@font-face{{font-family:'Source Han Sans SC VF';src:url('{FONT_SHS}') format('opentype');font-weight:250 900;font-style:normal;}}
@font-face{{font-family:'Source Han Serif CN';src:url('{FONT_SERIF}') format('opentype');font-weight:600;font-style:normal;}}
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{background:{PAPER};}}
body{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;color:{CIN};-webkit-font-smoothing:antialiased;font-weight:400;}}
.abs{{position:absolute;}}
.mono{{font-family:'Montserrat',sans-serif;}}
.shs{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;}}
.serif{{font-family:'Source Han Serif CN',serif;font-weight:600;}}
.hdr-l{{font-family:'Montserrat',sans-serif;font-weight:600;font-size:13px;letter-spacing:.22em;color:{CIN_56};}}
.hdr-r{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;font-weight:500;font-size:15px;letter-spacing:.08em;color:{CIN};}}
.kicker{{font-family:'Montserrat',sans-serif;font-weight:600;font-size:13px;letter-spacing:.18em;text-transform:uppercase;color:{CIN_56};}}
.kicker span{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;font-weight:500;letter-spacing:.08em;font-size:13px;}}
.lead{{font-family:'Source Han Serif CN',serif;font-weight:600;font-size:25px;line-height:1.3;color:{CIN};letter-spacing:.01em;}}
.lead .en{{font-family:'Montserrat',sans-serif;font-weight:600;letter-spacing:.15em;color:{CIN_56};font-size:12px;margin-left:10px;}}
.cap{{font-weight:400;font-size:17px;line-height:1.68;color:{CIN_78};}}
.num{{font-family:'Montserrat',sans-serif;font-weight:600;font-size:15px;color:{CIN_68};}}
.panel{{position:absolute;background:{CIN_04};border:1px solid {CIN_18};}}
.rule{{height:1px;background:{CIN_18};}}
.foot{{position:absolute;left:72px;top:1148px;width:1456px;display:flex;justify-content:space-between;
  font-family:'Montserrat',sans-serif;font-weight:500;font-size:12px;letter-spacing:.14em;color:{CIN_56};}}
.foot .zh{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;letter-spacing:.08em;font-size:13px;}}
svg{{display:block;}}
"""


def header(right):
    return f"""
<div class="abs hdr-l" style="left:72px;top:48px;">DATUM — 方孔盘 · LOGO SYSTEM</div>
<div class="abs hdr-r" style="right:72px;top:46px;">{right}</div>
"""


def footer(right="双郭 · 标准图形标"):
    return f"""
<div class="foot">
  <div class="zh">朱砂 #B33A2B × 纸白 #F6F1E7 · 双色系统</div>
  <div>{right}</div>
</div>
"""


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-canvas-width="1600" data-canvas-height="1200" style="width:1600px;height:1200px;">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>{COMMON_CSS}</style>
</head>
<body>
<main data-canvas-root style="width:1600px;height:1200px;position:relative;overflow:hidden;background:{PAPER};">
{body}
</main>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</body>
</html>
"""


# ── SVG 实例助手 ──────────────────────────────────────────────────────────
def svg_symbol(height, fg=CIN, bg=None, small=False, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{height}" height="{height}" '
            f'viewBox="0 0 96 96" role="img" aria-label="Datum 定盘图形标" {extra}>'
            f'{L.symbol_markup(fg, bg, small)}</svg>')


def _box_svg(parts, box, fg, width, extra=""):
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    out_h = width * h / w
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{out_h:.2f}" '
            f'viewBox="{minx:.2f} {miny:.2f} {w:.2f} {h:.2f}" role="img" aria-label="Datum 定盘" {extra}>'
            f'<g fill="{fg}">{body}</g></svg>')


def svg_lockup_h(width, fg=CIN, bg=None, extra=""):
    parts, box, _ = L.lockup_horizontal(fg, bg)
    return _box_svg(parts, box, fg, width, extra)


def svg_lockup_s(width, fg=CIN, bg=None, extra=""):
    parts, box, _ = L.lockup_stacked(fg, bg)
    return _box_svg(parts, box, fg, width, extra)


def svg_wordmark(width, fg=CIN, extra=""):
    parts, box, _ = L.wordmark(fg)
    return _box_svg(parts, box, fg, width, extra)


def svg_emblem(height, fg=PAPER, bg=CIN, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{height}" height="{height}" '
            f'viewBox="0 0 96 96" role="img" aria-label="Datum 定盘品牌章 · 定盘钱" {extra}>'
            f'{L.emblem_inner(fg, bg)}</svg>')


def partial_symbol(height, step, extra=""):
    parts = [L.circle_d(48, 48, L.DISC_R)]
    if step >= 1:
        parts += [L.circle_d(48, 48, L.RIM_R_OUT), L.circle_d(48, 48, L.RIM_R_IN)]
    if step >= 2:
        fx, fw, fr = L.FRAME_OUT
        ix, iw, ir = L.FRAME_IN
        parts += [L.rrect_d(fx, fx, fw, fw, fr), L.rrect_d(ix, ix, iw, iw, ir)]
    if step >= 3:
        hx, hs, hr = L.HOLE
        parts.append(L.rrect_d(hx, hx, hs, hs, hr))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{height}" height="{height}" '
            f'viewBox="0 0 96 96" role="img" aria-label="双郭构成" {extra}>'
            f'<path fill="{CIN}" fill-rule="evenodd" d="{" ".join(parts)}"/></svg>')


def tile_inline(px, shadow=False):
    s = L.TILE_COIN_H / 96.0
    left = 128 - L.TILE_COIN_H / 2
    flt = ""
    if shadow:
        flt = (f"filter:drop-shadow(0 {px * 0.055:.1f}px {px * 0.058:.1f}px rgba(80,22,14,.28)) "
               f"drop-shadow(0 {px * 0.006:.1f}px {px * 0.012:.1f}px rgba(80,22,14,.12));")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 256 256" '
            f'style="display:block;{flt}" role="img" aria-label="Datum 定盘 App 图标">'
            f'<rect x="25" y="25" width="206" height="206" rx="54" fill="{CIN}"/>'
            f'<g transform="translate({left:.2f} {left:.2f}) scale({s:.6f})">{L.symbol_markup(PAPER, CIN)}</g></svg>')


def wrong_circle_hole_svg(height):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{height}" height="{height}" viewBox="0 0 96 96" '
            f'role="img" aria-label="错误示例：圆孔">'
            f'<circle cx="48" cy="48" r="43" fill="{CIN}"/>'
            f'<circle cx="48" cy="48" r="37.2" fill="none" stroke="{PAPER}" stroke-width="2"/>'
            f'<rect x="35" y="35" width="26" height="26" rx="2" fill="none" stroke="{PAPER}" stroke-width="2.2"/>'
            f'<circle cx="48" cy="48" r="9" fill="{PAPER}"/></svg>')


# ────────────────────────────── 01 主标 ──────────────────────────────
def board_01():
    lock_w = 900.0
    _, box, _ = L.lockup_horizontal(PAPER, CIN)
    lock_h = lock_w * (box[3] - box[1]) / (box[2] - box[0])
    # hero: left 72 top 116, w 1456 h 716；锁合水平居中，垂直居中偏上
    lock_left = (1456 - lock_w) / 2
    lock_top = 248.0
    desc_top = lock_top + lock_h + 58
    body = f"""
{header('01 / 主标')}

<div class="abs" style="left:72px;top:116px;width:1456px;height:716px;background:{CIN};overflow:hidden;">
  <div class="abs mono" style="left:46px;top:38px;font-weight:600;font-size:12px;letter-spacing:.22em;color:{PAPER_72};">PRIMARY LOCKUP&nbsp;&nbsp;·&nbsp;&nbsp;横向主标</div>
  <div class="abs" style="right:-175px;bottom:-235px;opacity:.065;">{svg_emblem(540, PAPER, CIN)}</div>
  <div class="abs" style="left:{lock_left:.1f}px;top:{lock_top:.1f}px;width:{lock_w:.1f}px;">{svg_lockup_h(lock_w, PAPER, CIN)}</div>
  <div class="abs" style="left:0;top:{desc_top:.1f}px;width:1456px;text-align:center;font-family:'Source Han Sans SC VF';font-weight:400;font-size:28px;letter-spacing:.18em;color:{PAPER_82};">市场观察与 ETF 轮动工作台</div>
  <div class="abs mono" style="left:46px;bottom:36px;font-weight:500;font-size:12px;letter-spacing:.18em;color:{PAPER_58};">朱砂 #B33A2B × 纸白 #F6F1E7</div>
  <div class="abs mono" style="right:46px;bottom:36px;font-weight:500;font-size:12px;letter-spacing:.18em;color:{PAPER_58};">外圆内方 · 一孔定盘</div>
</div>

<div class="abs" style="left:72px;top:884px;width:1456px;display:grid;grid-template-columns:1.04fr 1.46fr 1.18fr;column-gap:56px;border-top:1px solid {CIN_26};padding-top:26px;">
  <div>
    <div class="kicker">MARK&nbsp;&nbsp;<span>图形标</span></div>
    <div class="lead" style="margin-top:12px;font-size:26px;">双郭 · 外圆内方</div>
    <div class="cap" style="margin-top:6px;font-size:17px;">一块朱砂圆盘，刻出外郭、内郭与方孔</div>
  </div>
  <div>
    <div class="kicker">WORDMARK&nbsp;&nbsp;<span>字标</span></div>
    <div class="lead" style="margin-top:12px;font-size:26px;">Datum 定盘</div>
    <div class="cap" style="margin-top:6px;font-size:17px;">Montserrat Bold × 思源宋体 SemiBold</div>
  </div>
  <div>
    <div class="kicker">COLOR&nbsp;&nbsp;<span>标准色</span></div>
    <div class="lead" style="margin-top:12px;font-size:26px;">朱砂 × 纸白</div>
    <div class="cap" style="margin-top:6px;font-size:17px;">#B33A2B · #F6F1E7，仅此两色</div>
  </div>
</div>
{footer('01 / 主标 · 双郭标准图形标')}
"""
    return page("Datum 定盘 · 01 主标", body)


# ────────────────────────────── 02 图形标 ──────────────────────────────
def board_02():
    # 左侧构造图
    px, py, pw, ph = 72, 112, 700, 690
    mark_h = 384
    mx = px + (pw - mark_h) / 2
    my = py + 104
    # 安全区
    sW = 318.0
    _, box, _ = L.lockup_horizontal()
    bw, bh = box[2] - box[0], box[3] - box[1]
    s_h = sW * bh / bw
    x_safe = (L.SYM_LOCK_H / 2) * (sW / bw)
    box_w, box_h = sW + 2 * x_safe, s_h + 2 * x_safe

    body = f"""
{header('02 / 图形标')}

<!-- 左：构造图 -->
<div class="abs" style="left:{px}px;top:{py}px;width:{pw}px;height:{ph}px;background:{CIN_04};border:1px solid {CIN_18};">
  <div class="abs mono" style="left:30px;top:28px;font-weight:600;font-size:12px;letter-spacing:.18em;color:{CIN_56};">CONSTRUCTION&nbsp;&nbsp;·&nbsp;&nbsp;96 × 96</div>
  <!-- 顶部尺寸线 -->
  <div class="abs" style="left:{mx - px:.1f}px;top:78px;width:{mark_h}px;height:1px;background:{CIN_40};"></div>
  <div class="abs" style="left:{mx - px:.1f}px;top:73px;width:1px;height:11px;background:{CIN_40};"></div>
  <div class="abs" style="left:{mx - px + mark_h:.1f}px;top:73px;width:1px;height:11px;background:{CIN_40};"></div>
  <div class="abs mono" style="left:0;top:52px;width:{pw}px;text-align:center;font-weight:600;font-size:14px;letter-spacing:.12em;color:{CIN_56};">96</div>
  <!-- 主图 -->
  <div class="abs" style="left:{mx - px:.1f}px;top:{my - py:.1f}px;">{svg_symbol(mark_h)}</div>
  <!-- 底部参数 -->
  <div class="abs" style="left:32px;right:32px;bottom:30px;display:grid;grid-template-columns:1fr 1.05fr 1.12fr 1.12fr 1.12fr;column-gap:14px;border-top:1px solid {CIN_18};padding-top:20px;">
    <div><div class="mono" style="font-weight:600;font-size:22px;letter-spacing:-.01em;">Ø 86</div><div class="cap" style="font-size:13.5px;margin-top:4px;line-height:1.4;">外轮廓</div></div>
    <div><div class="mono" style="font-weight:600;font-size:22px;letter-spacing:-.01em;">2</div><div class="cap" style="font-size:13.5px;margin-top:4px;line-height:1.4;">外郭线宽</div></div>
    <div><div class="mono" style="font-weight:600;font-size:22px;letter-spacing:-.01em;">2.2</div><div class="cap" style="font-size:13.5px;margin-top:4px;line-height:1.4;">内郭线宽</div></div>
    <div><div class="mono" style="font-weight:600;font-size:22px;letter-spacing:-.01em;">22 × 22</div><div class="cap" style="font-size:13.5px;margin-top:4px;line-height:1.4;">方孔</div></div>
    <div><div class="mono" style="font-weight:600;font-size:22px;letter-spacing:-.01em;">r 1.6</div><div class="cap" style="font-size:13.5px;margin-top:4px;line-height:1.4;">方孔圆角</div></div>
  </div>
</div>

<div class="abs" style="left:72px;top:832px;width:700px;">
  <div class="lead" style="font-size:28px;">双郭<span class="en">DOUBLE RIM</span></div>
  <div class="cap" style="margin-top:14px;font-size:18.5px;line-height:1.76;">外圆内方：一块朱砂圆盘上刻出外郭、内郭与方孔。双线并置，像一枚被擦亮的古钱；方孔是零点，盘面是基准——最朴素的「定盘」。<br>大尺寸品牌章「定盘钱」= 双郭 + 上「定」下「盘」铭文，用于封面与封套（见 05）。</div>
</div>

<!-- 右：构成 -->
<div class="abs" style="left:820px;top:116px;width:708px;">
  <div class="kicker">ANATOMY&nbsp;&nbsp;<span>构成</span></div>
  <div style="margin-top:24px;display:flex;align-items:center;gap:22px;height:60px;">
    <div style="width:60px;flex:none;">{partial_symbol(56, 1)}</div>
    <div><div class="lead" style="font-size:21px;">① 轮廓 + 外郭</div><div class="cap" style="font-size:15.5px;margin-top:2px;line-height:1.4;">Ø 86 圆盘，r37.2 一道 2 宽外郭</div></div>
  </div>
  <div style="margin-top:10px;display:flex;align-items:center;gap:22px;height:60px;">
    <div style="width:60px;flex:none;">{partial_symbol(56, 2)}</div>
    <div><div class="lead" style="font-size:21px;">② + 内郭</div><div class="cap" style="font-size:15.5px;margin-top:2px;line-height:1.4;">方孔外 32.4 方框，2.2 宽，圆角 2.4</div></div>
  </div>
  <div style="margin-top:10px;display:flex;align-items:center;gap:22px;height:60px;">
    <div style="width:60px;flex:none;">{partial_symbol(56, 3)}</div>
    <div><div class="lead" style="font-size:21px;">③ + 方孔</div><div class="cap" style="font-size:15.5px;margin-top:2px;line-height:1.4;">22 × 22 方孔，圆角 1.6；双郭成型</div></div>
  </div>
</div>

<!-- 右：安全区 -->
<div class="abs" style="left:820px;top:396px;width:708px;">
  <div class="kicker">CLEAR SPACE&nbsp;&nbsp;<span>安全区</span></div>
  <div style="margin-top:22px;display:flex;align-items:center;gap:26px;">
    <div style="position:relative;width:{box_w:.1f}px;height:{box_h:.1f}px;border:1px dashed {CIN_40};flex:none;">
      <span class="mono" style="position:absolute;left:{(x_safe - 14) / 2:.1f}px;top:{box_h / 2 - 8:.1f}px;font-size:12px;font-weight:600;color:{CIN_68};">x</span>
      <span class="mono" style="position:absolute;left:{box_w / 2 - 4:.1f}px;top:2px;font-size:12px;font-weight:600;color:{CIN_68};">x</span>
      <div style="position:absolute;left:{x_safe:.1f}px;top:{x_safe:.1f}px;">{svg_lockup_h(sW)}</div>
    </div>
    <div class="cap" style="width:280px;font-size:17px;line-height:1.78;flex:none;">x = 图形标高度 ÷ 2<br>主标四周净空不小于 x，<br>不与其他图形、文字或边线相接。</div>
  </div>
</div>

<!-- 右：最小尺寸 -->
<div class="abs" style="left:820px;top:650px;width:708px;">
  <div class="kicker">MINIMUM SIZE&nbsp;&nbsp;<span>最小尺寸</span></div>
  <div style="margin-top:34px;display:flex;align-items:flex-end;gap:26px;height:76px;">
    <div style="text-align:center;"><div style="height:68px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(16, small=True)}</div><div class="num" style="margin-top:10px;font-size:13px;">16 px</div></div>
    <div style="text-align:center;"><div style="height:68px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(20, small=True)}</div><div class="num" style="margin-top:10px;font-size:13px;">20 px</div></div>
    <div style="text-align:center;"><div style="height:68px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(24, small=True)}</div><div class="num" style="margin-top:10px;font-size:13px;">24 px</div></div>
    <div style="width:1px;height:48px;background:{CIN_26};margin:0 4px 24px;"></div>
    <div style="text-align:center;"><div style="height:68px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(32)}</div><div class="num" style="margin-top:10px;font-size:13px;">32 px</div></div>
    <div style="text-align:center;"><div style="height:68px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(48)}</div><div class="num" style="margin-top:10px;font-size:13px;">48 px</div></div>
    <div style="text-align:center;"><div style="height:68px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(64)}</div><div class="num" style="margin-top:10px;font-size:13px;">64 px</div></div>
  </div>
  <div class="cap" style="margin-top:28px;font-size:17.5px;line-height:1.78;">≤ 24 px 用极简版：只留圆盘与方孔，去掉双郭。<br>≥ 32 px 用双郭完整版；最小 16 px，横向主标 ≥ 240 px，竖向组合 ≥ 140 px。</div>
</div>
{footer('02 / 图形标 · 双郭几何')}
"""
    return page("Datum 定盘 · 02 图形标", body)


# ────────────────────────────── 03 组合与变体 ──────────────────────────────
def board_03():
    body = f"""
{header('03 / 组合与变体')}

<!-- Row 1 -->
<div class="panel" style="left:72px;top:112px;width:728px;height:336px;display:flex;align-items:center;justify-content:center;">
  {svg_lockup_h(560)}
</div>
<div class="abs" style="left:72px;top:462px;width:728px;">
  <div class="lead">横向主标<span class="en">PRIMARY LOCKUP</span></div>
  <div class="cap" style="margin-top:4px;font-size:16px;">页眉、侧栏与文档抬头的默认组合，优先使用。</div>
</div>

<div class="panel" style="left:828px;top:112px;width:700px;height:336px;display:flex;align-items:center;justify-content:center;">
  {svg_lockup_s(216)}
</div>
<div class="abs" style="left:828px;top:462px;width:700px;">
  <div class="lead">竖向组合<span class="en">STACKED</span></div>
  <div class="cap" style="margin-top:4px;font-size:16px;">方形版面、窄栏、启动画面与印章式排版。</div>
</div>

<!-- Row 2 -->
<div class="abs" style="left:72px;top:552px;width:460px;height:238px;background:{CIN};display:flex;align-items:center;justify-content:center;">
  {svg_lockup_h(340, PAPER, CIN)}
</div>
<div class="abs" style="left:72px;top:802px;width:460px;">
  <div class="lead" style="font-size:21px;">反白版<span class="en">REVERSE</span></div>
  <div class="cap" style="margin-top:4px;font-size:15.5px;line-height:1.6;">朱砂底上用纸白单色；图形标镂空透出朱砂底。</div>
</div>

<div class="panel" style="left:560px;top:552px;width:460px;height:238px;display:flex;align-items:center;justify-content:center;">
  {svg_wordmark(344)}
</div>
<div class="abs" style="left:560px;top:802px;width:460px;">
  <div class="lead" style="font-size:21px;">字标<span class="en">WORDMARK</span></div>
  <div class="cap" style="margin-top:4px;font-size:15.5px;line-height:1.6;">无图形位或极窄抬头时的紧凑露出。</div>
</div>

<div class="panel" style="left:1048px;top:552px;width:480px;height:238px;display:flex;align-items:center;justify-content:center;">
  {svg_symbol(122)}
</div>
<div class="abs" style="left:1048px;top:802px;width:480px;">
  <div class="lead" style="font-size:21px;">图形标<span class="en">SYMBOL</span></div>
  <div class="cap" style="margin-top:4px;font-size:15.5px;line-height:1.6;">头像、角标与受限空间；不替代含名称主标。</div>
</div>

<!-- Row 3 -->
<div class="panel" style="left:72px;top:902px;width:460px;height:136px;display:flex;align-items:center;justify-content:center;">
  {tile_inline(92, shadow=True)}
</div>
<div class="abs" style="left:72px;top:1050px;width:460px;">
  <div class="lead" style="font-size:19px;">App 图标<span class="en">APP ICON</span></div>
  <div class="cap" style="margin-top:3px;font-size:15.5px;line-height:1.5;">朱砂圆角方 + 纸白双郭；投影只属于桌面图标。</div>
</div>

<div class="panel" style="left:560px;top:902px;width:968px;height:136px;display:flex;align-items:center;gap:34px;padding-left:48px;">
  <div style="text-align:center;"><div style="height:54px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(16, small=True)}</div><div class="num" style="margin-top:8px;font-size:13px;">16</div></div>
  <div style="text-align:center;"><div style="height:54px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(24, small=True)}</div><div class="num" style="margin-top:8px;font-size:13px;">24</div></div>
  <div style="text-align:center;"><div style="height:54px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(32)}</div><div class="num" style="margin-top:8px;font-size:13px;">32</div></div>
  <div style="text-align:center;"><div style="height:54px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(48)}</div><div class="num" style="margin-top:8px;font-size:13px;">48</div></div>
  <div style="width:1px;height:64px;background:{CIN_26};margin-left:6px;margin-right:10px;"></div>
  <div>{svg_lockup_h(238)}</div>
  <div class="num" style="font-size:13px;letter-spacing:.04em;">最小宽度 240</div>
</div>
<div class="abs" style="left:560px;top:1050px;width:968px;">
  <div class="lead" style="font-size:19px;">小尺寸与最小宽度<span class="en">SMALL SIZES</span></div>
  <div class="cap" style="margin-top:3px;font-size:15.5px;line-height:1.5;">≤ 24 px 用极简版（去双郭，只留圆盘与方孔）；主标窄于 240 px 时改用图形标。</div>
</div>
{footer('03 / 组合与变体')}
"""
    return page("Datum 定盘 · 03 组合与变体", body)


# ────────────────────────────── 04 使用规范 ──────────────────────────────
def board_04():
    def misuse_box(x, y, inner, label):
        return f"""
<div class="abs" style="left:{x}px;top:{y}px;width:350px;height:172px;background:{CIN_06};display:flex;align-items:center;justify-content:center;">{inner}</div>
<div class="abs" style="left:{x}px;top:{y + 182}px;width:360px;font-size:15.5px;color:{CIN_78};line-height:1.4;"><span class="mono" style="font-weight:700;color:{CIN_40};margin-right:6px;">×</span>{label}</div>"""

    stretched = svg_lockup_h(150, extra='preserveAspectRatio="none" style="width:252px;height:82px;"')
    wrong_font = (
        '<div style="display:flex;align-items:center;gap:12px;">'
        f'<div style="display:flex;align-items:center;">{svg_symbol(58)}</div>'
        '<span style="font-family:\'Source Han Sans SC VF\';font-weight:800;font-size:44px;letter-spacing:-1px;color:' + CIN + ';">Datum</span>'
        '<span style="font-family:\'Source Han Sans SC VF\';font-weight:500;font-size:22px;letter-spacing:.08em;color:' + CIN + ';">定盘</span>'
        '</div>'
    )
    boxes = f"""
{misuse_box(800, 150, stretched, '不拉伸、压缩或变形')}
{misuse_box(1178, 150, svg_lockup_h(236, '#2F5D9B'), '不改用标准色以外的第三色')}
{misuse_box(800, 388, f'<div style="filter:drop-shadow(0 7px 6px rgba(80,22,14,.50));">{svg_lockup_h(236)}</div>', '不加投影、描边或发光')}
{misuse_box(1178, 388, f'<div style="transform:rotate(-11deg);">{svg_lockup_h(236)}</div>', '不旋转、倾斜或弯折')}
{misuse_box(800, 626, wrong_circle_hole_svg(122), '不移动方孔、不改成圆孔或改动双郭')}
{misuse_box(1178, 626, wrong_font, '不替换字标字体')}
"""

    body = f"""
{header('04 / 使用规范')}

<!-- 色彩 -->
<div class="abs" style="left:72px;top:116px;width:660px;">
  <div class="kicker">COLOR&nbsp;&nbsp;<span>标准色</span></div>
  <div style="display:flex;gap:24px;margin-top:24px;">
    <div style="width:300px;">
      <div style="position:relative;width:300px;height:148px;background:{CIN};">
        <div class="mono" style="position:absolute;left:18px;bottom:14px;font-weight:600;font-size:15px;letter-spacing:.10em;color:{PAPER_82};">#B33A2B</div>
      </div>
      <div class="lead" style="margin-top:12px;font-size:22px;">朱砂 <span class="en">CINNABAR</span></div>
      <div class="cap" style="margin-top:2px;font-size:16px;line-height:1.45;">主底色 · 图形与主字</div>
    </div>
    <div style="width:300px;">
      <div style="position:relative;width:300px;height:148px;background:{PAPER};border:1px solid {CIN_26};">
        <div class="mono" style="position:absolute;left:18px;bottom:14px;font-weight:600;font-size:15px;letter-spacing:.10em;color:{CIN};">#F6F1E7</div>
      </div>
      <div class="lead" style="margin-top:12px;font-size:22px;">纸白 <span class="en">PAPER</span></div>
      <div class="cap" style="margin-top:2px;font-size:16px;line-height:1.45;">镂空 · 底色与反白</div>
    </div>
  </div>
  <div class="cap" style="margin-top:22px;font-size:16.5px;">仅此两色：不加黑、金、青，也不用渐变与第三色。</div>
</div>

<!-- 字体 -->
<div class="abs" style="left:72px;top:472px;width:660px;">
  <div class="kicker">TYPE&nbsp;&nbsp;<span>字体</span></div>
  <div style="margin-top:24px;display:flex;align-items:center;gap:28px;height:68px;">
    <div class="mono" style="font-weight:700;font-size:52px;letter-spacing:-1.35px;width:238px;">Datum</div>
    <div><div class="lead" style="font-size:18px;">英文字标</div><div class="cap" style="margin-top:2px;font-size:15px;line-height:1.4;">Montserrat Bold · OFL</div></div>
  </div>
  <div style="margin-top:14px;display:flex;align-items:center;gap:28px;height:68px;">
    <div class="serif" style="font-size:52px;letter-spacing:4px;width:238px;">定盘</div>
    <div><div class="lead" style="font-size:18px;">中文名</div><div class="cap" style="margin-top:2px;font-size:15px;line-height:1.4;">思源宋体 SemiBold · OFL</div></div>
  </div>
  <div style="margin-top:14px;display:flex;align-items:center;gap:28px;height:48px;">
    <div class="shs" style="font-weight:500;font-size:22px;letter-spacing:.06em;width:238px;">市场观察与轮动</div>
    <div><div class="lead" style="font-size:18px;">说明文字</div><div class="cap" style="margin-top:2px;font-size:15px;line-height:1.4;">思源黑体 · PingFang SC</div></div>
  </div>
</div>

<!-- 底色适配 -->
<div class="abs" style="left:72px;top:790px;width:660px;">
  <div class="kicker">BACKGROUND&nbsp;&nbsp;<span>底色适配</span></div>
  <div style="display:flex;gap:24px;margin-top:24px;">
    <div style="width:300px;">
      <div style="width:300px;height:118px;background:{PAPER};border:1px solid {CIN_26};display:flex;align-items:center;justify-content:center;">{svg_lockup_h(190)}</div>
      <div class="cap" style="margin-top:10px;font-size:15.5px;">纸白底 · 朱砂标</div>
    </div>
    <div style="width:300px;">
      <div style="width:300px;height:118px;background:{CIN};display:flex;align-items:center;justify-content:center;">{svg_lockup_h(190, PAPER, CIN)}</div>
      <div class="cap" style="margin-top:10px;font-size:15.5px;">朱砂底 · 纸白标</div>
    </div>
  </div>
  <div class="cap" style="margin-top:18px;font-size:15.5px;line-height:1.65;">两色互为底与标；朱砂底镂空透朱砂，纸白底镂空透纸白。<br>不在照片或复杂背景上叠加半透明块。</div>
</div>

<!-- 禁用 -->
<div class="abs" style="left:800px;top:116px;width:720px;">
  <div class="kicker">MISUSE&nbsp;&nbsp;<span>禁用示例</span></div>
</div>
{boxes}

<div class="abs" style="left:800px;top:880px;width:728px;">
  <div class="kicker">RULES&nbsp;&nbsp;<span>使用要点</span></div>
  <div class="cap" style="margin-top:16px;font-size:16.8px;line-height:1.82;color:{CIN_78};">
    标志只用朱砂、纸白两色：纸白为底用朱砂标，朱砂为底用纸白标。<br>
    四周净空 ≥ x = 图形标高度 ÷ 2；不与其他图形、文字或边线相接。<br>
    屏幕最小：图形标 16 px（≤24 px 用极简版）；横向主标宽 240 px、竖向组合宽 140 px。<br>
    轻拟物投影只属于 App 图标；平面标志不加投影、描边、发光、渐变或旋转。
  </div>
</div>
{footer('04 / 使用规范')}
"""
    return page("Datum 定盘 · 04 使用规范", body)


# ────────────────────────────── 05 应用 ──────────────────────────────
def board_05():
    # 社交预览缩略（620×310，对应 1200×600 的 2:1 卡片）
    social = f"""
<div style="position:relative;width:620px;height:310px;background:{CIN};overflow:hidden;">
  <div class="mono" style="position:absolute;left:24px;top:20px;font-weight:600;font-size:10px;letter-spacing:.24em;color:{PAPER_72};">DATUM — 方孔盘</div>
  <div style="position:absolute;left:24px;top:40px;width:24px;height:1.5px;background:{PAPER_42};"></div>
  <div style="position:absolute;left:0;top:108px;width:620px;display:flex;justify-content:center;">{svg_lockup_h(400, PAPER, CIN)}</div>
  <div class="shs" style="position:absolute;left:0;top:184px;width:620px;text-align:center;font-weight:400;font-size:14.5px;letter-spacing:.20em;color:{PAPER_72};">市场观察与 ETF 轮动工作台</div>
</div>"""

    sidebar = f"""
<div style="position:absolute;left:0;top:0;width:664px;height:286px;background:{PAPER};border:1px solid {CIN_26};overflow:hidden;">
  <div style="position:absolute;left:0;top:0;bottom:0;width:196px;background:{CIN_06};border-right:1px solid {CIN_18};">
    <div style="position:absolute;left:18px;top:20px;">{svg_lockup_h(156)}</div>
    <div class="shs" style="position:absolute;left:22px;top:66px;font-size:14px;line-height:30px;color:{CIN_68};">看板<br>自选<br>指数行情</div>
    <div class="shs" style="position:absolute;left:12px;top:166px;width:172px;height:32px;background:{CIN};color:{PAPER};display:flex;align-items:center;padding-left:14px;font-size:13.5px;font-weight:500;">ETF 轮动</div>
    <div class="shs" style="position:absolute;left:22px;top:206px;font-size:14px;color:{CIN_68};">ETF 异动</div>
  </div>
  <div class="serif" style="position:absolute;left:226px;top:24px;font-size:20px;">ETF 轮动</div>
  <div style="position:absolute;left:226px;top:68px;width:140px;height:8px;background:{CIN_10};"></div>
  <div style="position:absolute;left:226px;top:88px;width:330px;height:8px;background:{CIN_10};"></div>
  <div style="position:absolute;left:226px;top:108px;width:252px;height:8px;background:{CIN_10};"></div>
  <div style="position:absolute;left:226px;top:150px;width:394px;height:100px;background:{CIN_04};border:1px solid {CIN_18};"></div>
  <div style="position:absolute;left:246px;top:172px;width:92px;height:8px;background:{CIN_40};"></div>
  <div style="position:absolute;left:246px;top:194px;width:200px;height:8px;background:{CIN_10};"></div>
</div>"""

    body = f"""
{header('05 / 应用')}

<!-- 左：App 图标 -->
<div class="abs" style="left:72px;top:112px;width:760px;height:500px;background:{CIN_04};border:1px solid {CIN_18};display:flex;align-items:center;justify-content:center;">
  {tile_inline(368, shadow=True)}
</div>
<div class="abs" style="left:72px;top:626px;width:760px;">
  <div class="lead" style="font-size:23px;">App 图标<span class="en">APP ICON</span></div>
  <div class="cap" style="margin-top:4px;font-size:16.5px;line-height:1.55;">朱砂圆角方 + 纸白双郭；轻拟物投影只属于桌面图标。</div>
</div>

<!-- 左：社交预览 -->
<div class="abs" style="left:72px;top:716px;width:760px;">
  <div class="kicker">SOCIAL PREVIEW&nbsp;&nbsp;<span>社交预览</span></div>
  <div style="margin-top:12px;width:620px;height:310px;">{social}</div>
  <div class="cap" style="margin-top:10px;font-size:15.5px;line-height:1.45;">2 : 1 朱砂红底 + 纸白横向主标；用于链接与分享卡片。</div>
</div>

<!-- 右：品牌章 -->
<div class="abs" style="left:864px;top:112px;width:664px;height:286px;background:{CIN};">
  <div class="abs" style="left:242px;top:24px;">{svg_emblem(176, PAPER, CIN)}</div>
  <div class="shs" style="position:absolute;left:0;bottom:26px;width:664px;text-align:center;font-size:15px;letter-spacing:.16em;color:{PAPER_82};">定盘钱 · 大尺寸品牌章</div>
</div>
<div class="abs" style="left:864px;top:410px;width:664px;">
  <div class="lead" style="font-size:21px;">品牌章<span class="en">BRAND EMBLEM</span></div>
  <div class="cap" style="margin-top:4px;font-size:16px;line-height:1.55;">双郭 + 上「定」下「盘」铭文；仅用于封面、封套、首屏，建议 ≥ 160 px。</div>
</div>

<!-- 右：界面抬头 -->
<div class="abs" style="left:864px;top:502px;width:664px;height:286px;">{sidebar}</div>
<div class="abs" style="left:864px;top:800px;width:664px;">
  <div class="lead" style="font-size:20px;">界面抬头<span class="en">SIDEBAR</span></div>
  <div class="cap" style="margin-top:3px;font-size:15.5px;line-height:1.5;">侧栏顶部用横向主标（156 px）；界面正文沿用思源黑体，配色只用朱砂与纸白。</div>
</div>

<!-- 右：小尺寸 -->
<div class="abs" style="left:864px;top:884px;width:664px;">
  <div class="kicker">SMALL SIZES&nbsp;&nbsp;<span>小尺寸</span></div>
  <div style="margin-top:24px;display:flex;align-items:flex-end;gap:26px;height:64px;">
    <div style="text-align:center;"><div style="height:58px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(16, small=True)}</div><div class="num" style="margin-top:8px;font-size:12.5px;">16 px</div></div>
    <div style="text-align:center;"><div style="height:58px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(24, small=True)}</div><div class="num" style="margin-top:8px;font-size:12.5px;">24 px</div></div>
    <div style="text-align:center;"><div style="height:58px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(32)}</div><div class="num" style="margin-top:8px;font-size:12.5px;">32 px</div></div>
    <div style="text-align:center;"><div style="height:58px;display:flex;align-items:flex-end;justify-content:center;">{svg_symbol(48)}</div><div class="num" style="margin-top:8px;font-size:12.5px;">48 px</div></div>
    <div style="text-align:center;"><div style="height:58px;display:flex;align-items:flex-end;justify-content:center;width:56px;">{tile_inline(56)}</div><div class="num" style="margin-top:8px;font-size:12.5px;">56 px 图标</div></div>
  </div>
  <div class="cap" style="margin-top:22px;font-size:15.5px;line-height:1.6;">≤ 24 px 用极简版（去双郭）；工具栏、角标与头像只使用图形标。</div>
</div>
{footer('05 / 应用')}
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