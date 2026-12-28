#!/usr/bin/env python3
"""生成 Datum · 定盘 Logo 简化候选对比板（1600×1200 固定画布 HTML）。

六个候选都从「定盘星」概念化简而来：留容器 / 去刻度 / 去管壁 / 实心反白 / 只留星点。
本文件只产出候选对比板，不覆盖 v2 定盘星母版与资产。
输出：docs/brand/boards/06-简化候选.html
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
CAP_TOP = _en_box[1]
CAP_C = CAP_TOP / 2

# ── 六个候选的图形定义 ────────────────────────────────────────────────────
# 每项：id, 中文名, 英文名, 描述, 视框 w/h, 矢量内容（纯黑）, 横向组合中的图形高度,
#       对比板大图展示高度, 组合说明（保留给 README / 后续扩展）
CANDS = [
    dict(
        no="01", name="单点", en="SINGLE POINT",
        desc="只留一颗星点——定盘星本身，删到不能再删。",
        w=24, h=24, lock_h=50, big_h=114,
        inner='<circle cx="12" cy="12" r="12" fill="#000"/>',
    ),
    dict(
        no="02", name="基准点", en="DATUM POINT",
        desc="圆环套中心点，测量学里的基准点符号。",
        w=46, h=46, lock_h=72, big_h=112,
        inner='<circle cx="23" cy="23" r="19.5" fill="none" stroke="#000" stroke-width="7"/>'
              '<circle cx="23" cy="23" r="7.5" fill="#000"/>',
    ),
    dict(
        no="03", name="水准管", en="LEVEL TUBE",
        desc="上一版去掉刻度线，只留管壁与居中气泡。",
        w=96, h=48, lock_h=76, big_h=96,
        inner='<rect x="4.5" y="4.5" width="87" height="39" rx="19.5" fill="none" stroke="#000" stroke-width="9"/>'
              '<circle cx="48" cy="24" r="11" fill="#000"/>',
    ),
    dict(
        no="04", name="实心管", en="SOLID LEVEL",
        desc="实心水准管、气泡留白，黑白最重、图标最醒目。",
        w=96, h=48, lock_h=76, big_h=96,
        inner='<rect x="0" y="0" width="96" height="48" rx="24" fill="#000"/>'
              '<circle cx="48" cy="24" r="12" fill="#fff"/>',
    ),
    dict(
        no="05", name="零点线", en="ZERO LINE",
        desc="去掉管壁，只留两条刻度线与中间的气泡点。",
        w=72, h=22, lock_h=52, big_h=84,
        inner='<path d="M4 11H17 M55 11H68" fill="none" stroke="#000" stroke-width="8" stroke-linecap="round"/>'
              '<circle cx="36" cy="11" r="11" fill="#000"/>',
    ),
    dict(
        no="06", name="落点", en="SET POINT",
        desc="气泡落定在一条水平基准线上，重心最低。",
        w=90, h=36, lock_h=56, big_h=98,
        inner='<path d="M3.75 32.25H86.25" fill="none" stroke="#000" stroke-width="7.5" stroke-linecap="round"/>'
              '<circle cx="45" cy="13" r="13" fill="#000"/>',
    ),
]


def mark_svg(c, height, extra=""):
    """按高度渲染该候选的图形标（viewBox 紧贴墨迹）。"""
    width = height * c["w"] / c["h"]
    return (f'<svg width="{width:.2f}" height="{height:.2f}" viewBox="0 0 {c["w"]} {c["h"]}" '
            f'aria-label="Datum 定盘 · {c["name"]}" {extra}>{c["inner"]}</svg>')


def lockup_svg(c, width, extra=""):
    """候选 + Datum + 定盘 的横向组合，viewBox 取实际墨迹外框。"""
    h = float(c["lock_h"])
    mw = h * c["w"] / c["h"]
    top = CAP_C - h / 2
    mark = (f'<g transform="translate(0 {top:.2f}) scale({h / c["h"]:.6f})">{c["inner"]}</g>')
    en_x = mw + GAP1 - _en_box[0]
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
            f'aria-label="Datum 定盘横向组合 · {c["name"]}" {extra}>'
            f'<g fill="#000">{"".join(parts)}</g></svg>')


def tile_html(c):
    """App 图标底板示意：56 px 白卡，图形按统一显示框等比适配。"""
    box_w, box_h = 40.0, 32.0
    if c["w"] / c["h"] >= box_w / box_h:
        w = box_w
        h = box_w * c["h"] / c["w"]
    else:
        h = box_h
        w = box_h * c["w"] / c["h"]
    svg = (f'<svg width="{w:.2f}" height="{h:.2f}" viewBox="0 0 {c["w"]} {c["h"]}">{c["inner"]}</svg>')
    return (f'<div style="width:56px;height:56px;border-radius:15px;background:#fff;'
            f'box-shadow:0 5px 12px rgba(0,0,0,.16),0 0 0 1px rgba(0,0,0,.04);'
            f'display:flex;align-items:center;justify-content:center;flex:none;">{svg}</div>')


def card(c):
    smalls = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px;">'
        f'{mark_svg(c, px)}'
        f'<span style="font-family:Montserrat,sans-serif;font-weight:500;font-size:11.5px;color:{GRAY};">{px}</span>'
        f'</div>'
        for px in (16, 24, 32)
    )
    return f'''
<section style="border:1px solid {BORDER};background:#fff;padding:24px 26px 22px 26px;display:flex;flex-direction:column;overflow:hidden;">
  <div style="display:flex;align-items:baseline;gap:12px;white-space:nowrap;">
    <span style="font-family:Montserrat,sans-serif;font-weight:600;font-size:14px;letter-spacing:.06em;color:{GRAY};">{c["no"]}</span>
    <span style="font-weight:600;font-size:25px;line-height:1;letter-spacing:.02em;">{c["name"]}</span>
    <span style="font-family:Montserrat,sans-serif;font-weight:600;font-size:12.5px;letter-spacing:.16em;color:{GRAY};">{c["en"]}</span>
  </div>
  <p style="margin-top:9px;font-size:15.5px;line-height:1.45;color:{GRAY};">{c["desc"]}</p>
  <div style="margin-top:15px;height:178px;background:{STAGE};border:1px solid #EFEFF2;display:flex;align-items:center;justify-content:center;">
    {mark_svg(c, c["big_h"])}
  </div>
  <div style="margin-top:17px;display:flex;align-items:center;justify-content:space-between;gap:18px;padding-right:4px;">
    {lockup_svg(c, 286)}
    {tile_html(c)}
  </div>
  <div style="margin-top:15px;display:flex;align-items:flex-end;justify-content:space-between;">
    <div style="display:flex;align-items:flex-end;gap:26px;padding-left:6px;">{smalls}</div>
    <span style="font-size:13px;color:{GRAY};line-height:1.4;padding-bottom:2px;">16 / 24 / 32 px</span>
  </div>
</section>'''


def build():
    cards = "".join(card(c) for c in CANDS)
    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-canvas-width="1600" data-canvas-height="1200" style="width:1600px;height:1200px;">
<head>
<meta charset="UTF-8">
<title>Datum 定盘 · 简化候选</title>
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
    <span style="font-weight:500;font-size:16px;letter-spacing:.04em;color:{GRAY};">06 / 简化候选</span>
  </header>
  <div style="position:absolute;left:72px;top:92px;width:1456px;display:flex;align-items:baseline;gap:16px;white-space:nowrap;">
    <span style="font-weight:600;font-size:22px;letter-spacing:.01em;">简化候选</span>
    <span style="font-size:16px;color:{GRAY};">同一个「定盘星」概念继续做减法：六种更轻的图形，选定一个后再展开整套规范与资产。</span>
  </div>
  <div style="position:absolute;left:64px;top:138px;width:1472px;height:964px;display:grid;grid-template-columns:repeat(3,1fr);column-gap:24px;row-gap:24px;">
    {cards}
  </div>
  <footer style="position:absolute;left:72px;top:1118px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;font-size:13.5px;color:{GRAY};letter-spacing:.01em;">
    <span>全部为纯黑 / 纸白单色；字标、间距与 01–05 号规范一致。</span>
    <span>回复编号即可选定，随后更新 01–05 号规范板与 SVG / PNG 资产。</span>
  </footer>
</div>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</main>
</body>
</html>
"""
    out = OUT / "06-简化候选.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html))


if __name__ == "__main__":
    build()