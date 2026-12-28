#!/usr/bin/env python3
"""生成 Datum · 定盘 Logo 罗盘方向候选板（1600×1200 固定画布 HTML）。

四个方向共用「定盘星放进罗盘」的概念：外方内圆是盘，盘心一点是星；针定则向定，向定则盘定。
  A 方盘罗经 —— 外方内圆 + 四正刻度 + 中轴定针
  B 八向罗盘 —— 单外环 + 八方刻度 + 中轴定针
  C 刻度罗经 —— 双环 + 二十四向刻度 + 中轴定针
  D 轮动罗盘 —— 双环 + 二十四向刻度 + 45° 偏转定针

本文件只产出候选对比板，不覆盖已有母版与资产。
输出：docs/brand/boards/07-罗盘方向.html
"""
import math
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

GRAY = "#6E6E73"
BORDER = "#E7E7EA"
STAGE = "#FAFAFB"

FS = 100.0
EN_TRACK = L.EN_TRACK
ZH_SIZE = L.ZH_SIZE
ZH_TRACK = L.ZH_TRACK
GAP1 = L.GAP1_INK
GAP2 = L.GAP2_INK

_en_d, _en_box, _en_w = L.text_block(L.FONT_EN, "Datum", FS, EN_TRACK)
_zh_d, _zh_box, _zh_w = L.text_block(L.FONT_ZH, "定盘", ZH_SIZE, ZH_TRACK)
CAP_C = _en_box[1] / 2


# ── 罗盘构件 ──────────────────────────────────────────────────────────────
def ticks(r1, r2, angles, w):
    """以 (48,48) 为圆心的径向刻度线（圆端）。angles 以 12 点方向为 0°、顺时针。"""
    parts = []
    for a in angles:
        rad = math.radians(a - 90)
        x1 = 48 + r1 * math.cos(rad)
        y1 = 48 + r1 * math.sin(rad)
        x2 = 48 + r2 * math.cos(rad)
        y2 = 48 + r2 * math.sin(rad)
        parts.append(f"M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}")
    return (f'<path d="{" ".join(parts)}" fill="none" stroke="#000" '
            f'stroke-width="{w}" stroke-linecap="round"/>')


def needle(length, halfw, angle, stroke):
    """双色定针：指向端实心、尾端留白描边；length 为圆心到针尖的距离。"""
    a = math.radians(angle - 90)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    nx, ny = 48 + dx * length, 48 + dy * length
    sx, sy = 48 - dx * length, 48 - dy * length
    mx, my = 48 + px * halfw, 48 + py * halfw
    mx2, my2 = 48 - px * halfw, 48 - py * halfw
    return (f'<path d="M{sx:.2f} {sy:.2f}L{mx:.2f} {my:.2f}L{mx2:.2f} {my2:.2f}Z" fill="#fff" '
            f'stroke="#000" stroke-width="{stroke}" stroke-linejoin="round"/>'
            f'<path d="M{nx:.2f} {ny:.2f}L{mx:.2f} {my:.2f}L{mx2:.2f} {my2:.2f}Z" fill="#000"/>')


def minor_angles(step, major):
    return [a for a in range(0, 360, step) if a % major != 0]


def pivot(r, stroke):
    return f'<circle cx="48" cy="48" r="{r}" fill="#fff" stroke="#000" stroke-width="{stroke}"/>'


def mark_square():
    return (96, 96, '<rect x="5" y="5" width="86" height="86" rx="13" fill="none" stroke="#000" stroke-width="7"/>'
                    '<circle cx="48" cy="48" r="31" fill="none" stroke="#000" stroke-width="5"/>'
                    + ticks(23.5, 26.8, range(0, 360, 90), 3.4)
                    + needle(18.6, 6.8, 0, 3.0)
                    + pivot(3.2, 2.4))


def mark_eight():
    return (96, 96, '<circle cx="48" cy="48" r="43" fill="none" stroke="#000" stroke-width="6.5"/>'
                    + ticks(29.2, 34.3, range(0, 360, 45), 3.4)
                    + needle(23.6, 8.0, 0, 3.4)
                    + pivot(4.0, 2.8))


def mark_dial():
    return (96, 96, '<circle cx="48" cy="48" r="43" fill="none" stroke="#000" stroke-width="6"/>'
                    '<circle cx="48" cy="48" r="34.8" fill="none" stroke="#000" stroke-width="1.8"/>'
                    + ticks(28.0, 31.8, range(0, 360, 45), 3.2)
                    + ticks(29.7, 31.7, minor_angles(15, 45), 1.8)
                    + needle(24.4, 7.2, 0, 3.2)
                    + pivot(3.6, 2.6))


def mark_spin():
    return (96, 96, '<circle cx="48" cy="48" r="43" fill="none" stroke="#000" stroke-width="6"/>'
                    '<circle cx="48" cy="48" r="34.8" fill="none" stroke="#000" stroke-width="1.8"/>'
                    + ticks(28.0, 31.8, range(0, 360, 45), 3.2)
                    + ticks(29.7, 31.7, minor_angles(15, 45), 1.8)
                    + needle(24.4, 7.2, 45, 3.2)
                    + pivot(3.6, 2.6))


# 小尺寸简化版：去掉刻度线，略加粗轮廓与定针
def mark_square_small():
    return (96, 96, '<rect x="5" y="5" width="86" height="86" rx="13" fill="none" stroke="#000" stroke-width="8"/>'
                    '<circle cx="48" cy="48" r="31" fill="none" stroke="#000" stroke-width="6"/>'
                    + needle(19.2, 7.4, 0, 3.2)
                    + pivot(3.6, 2.6))


def mark_eight_small():
    return (96, 96, '<circle cx="48" cy="48" r="43" fill="none" stroke="#000" stroke-width="7.5"/>'
                    + needle(23.6, 8.6, 0, 3.6)
                    + pivot(4.2, 2.8))


def mark_dial_small():
    return (96, 96, '<circle cx="48" cy="48" r="43" fill="none" stroke="#000" stroke-width="7"/>'
                    '<circle cx="48" cy="48" r="34.8" fill="none" stroke="#000" stroke-width="2.4"/>'
                    + needle(24.4, 7.8, 0, 3.4)
                    + pivot(3.8, 2.6))


def mark_spin_small():
    return (96, 96, '<circle cx="48" cy="48" r="43" fill="none" stroke="#000" stroke-width="7"/>'
                    '<circle cx="48" cy="48" r="34.8" fill="none" stroke="#000" stroke-width="2.4"/>'
                    + needle(24.4, 7.8, 45, 3.4)
                    + pivot(3.8, 2.6))


CANDS = [
    dict(
        key="A", name="方盘罗经", en="SQUARE LUOPAN",
        desc="罗盘本相：外方内圆，四正刻度收拢一枚定针。<br>盘先定，针才定，最贴合「定盘」二字。",
        note="96×96 · 方盘 86 · 圆环 Ø62 · 定针 37.2",
        mark=mark_square, small=mark_square_small, lock_h=72,
    ),
    dict(
        key="B", name="八向罗盘", en="EIGHT-WAY COMPASS",
        desc="最干净的一版罗盘：一圈外环、八方刻度、<br>一枚中轴定针。线条少而不空，小尺寸也稳。",
        note="96×96 · 外环 Ø86 · 八向刻度 · 定针 47.2",
        mark=mark_eight, small=mark_eight_small, lock_h=72,
    ),
    dict(
        key="C", name="刻度罗经", en="DEGREE DIAL",
        desc="双环夹二十四向刻度，对应传统罗盘的二十四山。<br>仪器感最强，远看是盘，近看是刻度。",
        note="96×96 · 双环 Ø86 / Ø69.6 · 24 刻度 · 定针 48.8",
        mark=mark_dial, small=mark_dial_small, lock_h=72,
    ),
    dict(
        key="D", name="轮动罗盘", en="ROTATING NEEDLE",
        desc="刻度罗经把定针偏转 45°：定盘不是不动，<br>而是每次按刻度重新定方向，呼应每周轮动。",
        note="96×96 · 双环 Ø86 / Ø69.6 · 24 刻度 · 斜针 45°",
        mark=mark_spin, small=mark_spin_small, lock_h=72,
    ),
]


def mark_svg(c, height, small=False):
    _, _, inner = (c["small"] if small else c["mark"])()
    return (f'<svg width="{height}" height="{height}" viewBox="0 0 96 96" '
            f'aria-label="Datum 定盘 · {c["name"]}">{inner}</svg>')


def lockup_svg(c, width):
    _, _, inner = c["mark"]()
    h = float(c["lock_h"])
    top = CAP_C - h / 2
    mark = f'<g transform="translate(0 {top:.2f}) scale({h / 96.0:.6f})">{inner}</g>'
    en_x = h + GAP1 - _en_box[0]
    zh_x = en_x + _en_box[2] + GAP2 - _zh_box[0]
    minx = 0.0
    maxx = zh_x + _zh_box[2]
    miny = min(top, _en_box[1], _zh_box[1])
    maxy = max(top + h, _en_box[3], _zh_box[3])
    w, hh = maxx - minx, maxy - miny
    parts = [mark,
             f'<path transform="translate({en_x:.2f} 0)" d="{_en_d}"/>',
             f'<path transform="translate({zh_x:.2f} 0)" d="{_zh_d}"/>']
    return (f'<svg width="{width:.2f}" height="{width * hh / w:.2f}" '
            f'viewBox="{minx:.2f} {miny:.2f} {w:.2f} {hh:.2f}" '
            f'aria-label="Datum 定盘横向组合 · {c["name"]}">'
            f'<g fill="#000">{"".join(parts)}</g></svg>')


def tile_html(c):
    return (f'<div style="width:56px;height:56px;border-radius:15px;background:#fff;'
            f'box-shadow:0 5px 12px rgba(0,0,0,.16),0 0 0 1px rgba(0,0,0,.04);'
            f'display:flex;align-items:center;justify-content:center;flex:none;">{mark_svg(c, 38)}</div>')


def card(c):
    smalls = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:5px;">'
        f'{mark_svg(c, px, small=(px < 32))}'
        f'<span style="font-family:Montserrat,sans-serif;font-weight:500;font-size:11.5px;color:{GRAY};">{px}</span>'
        f'</div>'
        for px in (16, 24, 32)
    )
    return f'''
<section style="border:1px solid {BORDER};background:#fff;padding:26px;display:flex;overflow:hidden;">
  <div style="width:304px;flex:none;display:flex;flex-direction:column;">
    <div style="width:304px;height:304px;background:{STAGE};border:1px solid #EFEFF2;display:flex;align-items:center;justify-content:center;">
      {mark_svg(c, 240)}
    </div>
    <p style="margin-top:10px;font-size:12px;line-height:1.5;color:{GRAY};white-space:nowrap;">{c["note"]}</p>
  </div>
  <div style="flex:1;min-width:0;margin-left:26px;display:flex;flex-direction:column;justify-content:space-between;">
    <div>
      <div style="display:flex;align-items:baseline;gap:10px;white-space:nowrap;">
        <span style="font-family:Montserrat,sans-serif;font-weight:600;font-size:14px;letter-spacing:.06em;color:{GRAY};">{c["key"]}</span>
        <span style="font-weight:600;font-size:25px;line-height:1;letter-spacing:.02em;">{c["name"]}</span>
      </div>
      <div style="margin-top:7px;font-family:Montserrat,sans-serif;font-weight:600;font-size:11.5px;letter-spacing:.16em;color:{GRAY};">{c["en"]}</div>
      <p style="margin-top:12px;font-size:15px;line-height:1.62;color:{GRAY};">{c["desc"]}</p>
    </div>
    <div>{lockup_svg(c, 330)}</div>
    <div style="display:flex;align-items:flex-end;justify-content:space-between;padding-right:2px;">
      <div style="display:flex;align-items:flex-end;gap:22px;padding-left:2px;">{smalls}</div>
      <div style="display:flex;flex-direction:column;align-items:center;gap:5px;">
        {tile_html(c)}
        <span style="font-size:11.5px;color:{GRAY};line-height:1;">图标</span>
      </div>
    </div>
  </div>
</section>'''


def build():
    cards = "".join(card(c) for c in CANDS)
    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-canvas-width="1600" data-canvas-height="1200" style="width:1600px;height:1200px;">
<head>
<meta charset="UTF-8">
<title>Datum 定盘 · 罗盘方向</title>
<style>
@font-face{{font-family:'Montserrat';src:url('{FONT_M500}') format('truetype');font-weight:500;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M600}') format('truetype');font-weight:600;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M700}') format('truetype');font-weight:700;font-style:normal;}}
@font-face{{font-family:'Source Han Sans SC VF';src:url('{FONT_SHS}') format('opentype');font-weight:250 900;font-style:normal;}}
@font-face{{font-family:'Source Han Serif CN';src:url('{FONT_SERIF}') format('opentype');font-weight:600;font-style:normal;}}
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{background:#fff;}}
body{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;color:#000;-webkit-font-smoothing:antialiased;font-weight:400;}}
svg{{display:block;}}
</style>
</head>
<body style="width:1600px;height:1200px;">
<main data-canvas-root style="width:1600px;height:1200px;position:relative;display:flex;flex-direction:column;background:#fff;">
<div style="position:relative;width:1600px;height:1168px;flex:none;">
  <header style="position:absolute;left:72px;top:50px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;">
    <span style="font-family:Montserrat,sans-serif;font-weight:600;font-size:15px;letter-spacing:.2em;text-transform:uppercase;">DATUM — LOGO SYSTEM</span>
    <span style="font-weight:500;font-size:16px;letter-spacing:.04em;color:{GRAY};">07 / 罗盘方向</span>
  </header>
  <div style="position:absolute;left:72px;top:92px;width:1456px;display:flex;align-items:baseline;gap:16px;white-space:nowrap;">
    <span style="font-weight:600;font-size:22px;letter-spacing:.01em;">罗盘方向</span>
    <span style="font-size:16px;color:{GRAY};">把「定盘星」放进罗盘：外方内圆是盘，盘心一点是星；针定则向定，向定则盘定。</span>
  </div>
  <div style="position:absolute;left:64px;top:138px;width:1472px;height:964px;display:grid;grid-template-columns:repeat(2,1fr);column-gap:24px;row-gap:24px;">
    {cards}
  </div>
  <footer style="position:absolute;left:72px;top:1118px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;font-size:13.5px;color:{GRAY};letter-spacing:.01em;">
    <span>16 / 24 px 用去刻度简化版；字标、间距与 01–05 号规范一致，纯黑 / 纸白两色。</span>
    <span>回复字母即可选定（如「选 C」），随后展开完整规范与资产。</span>
  </footer>
</div>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</main>
</body>
</html>
"""
    out = OUT / "07-罗盘方向.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html))


if __name__ == "__main__":
    build()