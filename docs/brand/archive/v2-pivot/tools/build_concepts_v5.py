#!/usr/bin/env python3
"""生成 Datum · 定盘 Logo 全新概念候选板（1600×1200 固定画布 HTML）。

抛开罗盘与水准管，六个气质与造型机制完全不同的方向：
  A D 中一点 —— 字标即标志：基准点落进 D 的字腔
  B 定印     —— 汉字方印：黑底白文「定」
  C 方孔盘   —— 外圆内方：负形方孔的圆盘
  D 准星     —— 四向准星收拢于中心一点
  E 盘 D     —— 实心黑盘反白 D
  F 三角点   —— 测量学三角点：三角框定，中心落点

输出：docs/brand/boards/08-全新概念.html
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
_d_D, _boxD, _advD = L.text_block(L.FONT_EN, "D", FS, EN_TRACK)
_d_atum, _boxA, _advA = L.text_block(L.FONT_EN, "atum", FS, EN_TRACK)
CAP_C = _en_box[1] / 2


# ── 六个候选的图形定义（96 × 96，纯黑） ──────────────────────────────────
def _ding():
    d, box, _ = L.text_block(L.FONT_ZH, "定", FS, 0)
    minx, miny, maxx, maxy = box
    s = 56.0 / (maxy - miny)
    tx = 48 - (minx + maxx) / 2 * s
    ty = 48 - (miny + maxy) / 2 * s
    return ('<rect x="5" y="5" width="86" height="86" rx="19" fill="#000"/>'
            f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})"><path fill="#fff" d="{d}"/></g>')


def _coin():
    return ('<circle cx="48" cy="48" r="43" fill="#000"/>'
            '<rect x="35" y="35" width="26" height="26" rx="2" fill="#fff"/>')


def _reticle():
    return ('<path d="M48 5V27 M48 69V91 M5 48H27 M69 48H91" fill="none" stroke="#000" '
            'stroke-width="9" stroke-linecap="round"/>'
            '<circle cx="48" cy="48" r="7.5" fill="#000"/>')


def _disc_d():
    minx, miny, maxx, maxy = _boxD
    s = 44.0 / (maxy - miny)
    tx = 48 - (minx + maxx) / 2 * s
    ty = 48 - (miny + maxy) / 2 * s
    return ('<circle cx="48" cy="48" r="43" fill="#000"/>'
            f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})">'
            f'<path fill="#fff" d="{_d_D}"/></g>')


def _tri():
    return ('<polygon points="48,11 84,74 12,74" fill="none" stroke="#000" '
            'stroke-width="9" stroke-linejoin="round"/>'
            '<circle cx="48" cy="58" r="8.5" fill="#000"/>')


def _d_point():
    # Montserrat Bold "D" + 字腔里的基准点（原始字形坐标，移入 96 画布）
    return ('<g transform="translate(4.5 83)">'
            f'<path fill="#000" d="{_d_D}"/>'
            '<circle cx="44.5" cy="-35" r="8" fill="#000"/></g>')


def _d_point_small():
    return ('<g transform="translate(4.5 83)">'
            f'<path fill="#000" d="{_d_D}"/>'
            '<circle cx="44.5" cy="-35" r="10.5" fill="#000"/></g>')


def symbol_svg(inner, size, extra=""):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 96 96" '
            f'aria-label="Datum 定盘" {extra}>{inner}</svg>')


def lockup_mark_svg(inner, mh, width):
    top = CAP_C - mh / 2
    mark = f'<g transform="translate(0 {top:.2f}) scale({mh / 96.0:.6f})">{inner}</g>'
    en_x = mh + GAP1 - _en_box[0]
    zh_x = en_x + _en_box[2] + GAP2 - _zh_box[0]
    maxx = zh_x + _zh_box[2]
    miny = min(top, _en_box[1], _zh_box[1])
    maxy = max(top + mh, _en_box[3], _zh_box[3])
    w, hh = maxx, maxy - miny
    parts = [mark,
             f'<path transform="translate({en_x:.2f} 0)" d="{_en_d}"/>',
             f'<path transform="translate({zh_x:.2f} 0)" d="{_zh_d}"/>']
    return (f'<svg width="{width:.2f}" height="{width * hh / w:.2f}" '
            f'viewBox="0 {miny:.2f} {w:.2f} {hh:.2f}" aria-label="Datum 定盘横向组合">'
            f'<g fill="#000">{"".join(parts)}</g></svg>')


def lockup_wordmark_svg(width):
    zh_x = _advD + _boxA[2] + GAP2 - _zh_box[0]
    minx = _boxD[0]
    maxx = zh_x + _zh_box[2]
    miny = min(_boxD[1], _zh_box[1])
    maxy = max(_boxD[3], _zh_box[3])
    w, hh = maxx - minx, maxy - miny
    parts = [f'<path d="{_d_D}"/>',
             '<circle cx="44.5" cy="-35" r="8" fill="#000"/>',
             f'<path transform="translate({_advD:.2f} 0)" d="{_d_atum}"/>',
             f'<path transform="translate({zh_x:.2f} 0)" d="{_zh_d}"/>']
    return (f'<svg width="{width:.2f}" height="{width * hh / w:.2f}" '
            f'viewBox="{minx:.2f} {miny:.2f} {w:.2f} {hh:.2f}" aria-label="Datum 定盘字标">'
            f'<g fill="#000">{"".join(parts)}</g></svg>')


CANDS = [
    dict(
        key="A", name="D 中一点", en="POINT IN D",
        desc="把基准点放进 D 的字腔：不改字形，只在 D 里落一点。<br>字标本身就是标志，克制、聪明，最耐看。",
        note="96×96 · D 字高 70 · 字腔基准点 r8",
        inner=_d_point, small=_d_point_small, lock="wordmark", lock_h=0,
    ),
    dict(
        key="B", name="定印", en="DING SEAL",
        desc="把「定」字刻进一枚圆角方印。黑底白文、四角收圆，<br>东方印记的稳重与定力，一眼记住。",
        note="96×96 · 方印 86 · 圆角 19 · 定字高 56",
        inner=_ding, small=_ding, lock="mark", lock_h=64,
    ),
    dict(
        key="C", name="方孔盘", en="COIN DISC",
        desc="外圆内方，一枚被简到极致的历史铜钱。圆是盘、<br>方孔是基准，传统金融符号里最干净的一版。",
        note="96×96 · 外圆 Ø86 · 方孔 26 · 圆角 2",
        inner=_coin, small=_coin, lock="mark", lock_h=64,
    ),
    dict(
        key="D", name="准星", en="RETICLE",
        desc="四向准星向中心收拢于一点。仪器里的瞄准与校准，<br>精确、冷静，技术感最强的一版。",
        note="96×96 · 四臂长 22 · 杆宽 9 · 中心点 r7.5",
        inner=_reticle, small=_reticle, lock="mark", lock_h=68,
    ),
    dict(
        key="E", name="盘 D", en="D IN DISC",
        desc="实心黑盘反白出一个 D，盘与首字母合为一形。<br>黑白对比最强，缩到 App 图标仍然稳。",
        note="96×96 · 黑盘 Ø86 · D 字高 44",
        inner=_disc_d, small=_disc_d, lock="mark", lock_h=68,
    ),
    dict(
        key="F", name="三角点", en="TRIANGULATION POINT",
        desc="测量学里的三角点：三角框定，中心落点，<br>把一处基准钉在大地上。最几何、最工程师的一版。",
        note="96×96 · 三角高 63 · 描边 9 · 中心点 r8.5",
        inner=_tri, small=_tri, lock="mark", lock_h=68,
    ),
]


def tile_html(c):
    inner = c["inner"]() if c["key"] != "A" else _d_point()
    size = 42 if c["key"] == "A" else 38
    return (f'<div style="width:56px;height:56px;border-radius:15px;background:#fff;'
            f'box-shadow:0 5px 12px rgba(0,0,0,.16),0 0 0 1px rgba(0,0,0,.04);'
            f'display:flex;align-items:center;justify-content:center;flex:none;">'
            f'{symbol_svg(inner, size)}</div>')


def card(c):
    smalls = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:5px;">'
        f'{symbol_svg((c["small"]() if px < 24 else c["inner"]()), px)}'
        f'<span style="font-family:Montserrat,sans-serif;font-weight:500;font-size:11.5px;color:{GRAY};">{px}</span>'
        f'</div>'
        for px in (16, 24, 32)
    )
    # 字标版按视觉字高与其他组合对齐（约 38.5 px cap height），其余组合统一 286 px 宽
    lock = lockup_wordmark_svg(248) if c["lock"] == "wordmark" else lockup_mark_svg(c["inner"](), c["lock_h"], 286)
    return f'''
<section style="border:1px solid {BORDER};background:#fff;padding:24px 26px 22px 26px;display:flex;flex-direction:column;overflow:hidden;">
  <div style="display:flex;align-items:baseline;gap:12px;white-space:nowrap;">
    <span style="font-family:Montserrat,sans-serif;font-weight:600;font-size:14px;letter-spacing:.06em;color:{GRAY};">{c["key"]}</span>
    <span style="font-weight:600;font-size:25px;line-height:1;letter-spacing:.02em;">{c["name"]}</span>
    <span style="font-family:Montserrat,sans-serif;font-weight:600;font-size:12.5px;letter-spacing:.16em;color:{GRAY};">{c["en"]}</span>
  </div>
  <p style="margin-top:9px;font-size:15.5px;line-height:1.45;color:{GRAY};">{c["desc"]}</p>
  <div style="margin-top:15px;height:178px;background:{STAGE};border:1px solid #EFEFF2;display:flex;align-items:center;justify-content:center;">
    {symbol_svg(c["inner"](), 142)}
  </div>
  <div style="margin-top:17px;height:62px;display:flex;align-items:center;justify-content:space-between;gap:18px;padding-right:4px;">
    {lock}
    {tile_html(c)}
  </div>
  <div style="margin-top:13px;display:flex;align-items:flex-end;justify-content:space-between;">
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
<title>Datum 定盘 · 全新概念</title>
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
    <span style="font-weight:500;font-size:16px;letter-spacing:.04em;color:{GRAY};">08 / 全新概念</span>
  </header>
  <div style="position:absolute;left:72px;top:92px;width:1456px;display:flex;align-items:baseline;gap:16px;white-space:nowrap;">
    <span style="font-weight:600;font-size:22px;letter-spacing:.01em;">全新概念</span>
    <span style="font-size:16px;color:{GRAY};">抛开罗盘与水准管，六种完全不同的造型机制：字腔、字印、负形、准星、反白、三角点。</span>
  </div>
  <div style="position:absolute;left:64px;top:138px;width:1472px;height:964px;display:grid;grid-template-columns:repeat(3,1fr);column-gap:24px;row-gap:24px;">
    {cards}
  </div>
  <footer style="position:absolute;left:72px;top:1118px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;font-size:13.5px;color:{GRAY};letter-spacing:.01em;">
    <span>全部为纯黑 / 纸白单色；字标、间距沿用现有规范，选定后再展开整套规范与资产。</span>
    <span>回复字母即可选定（如「选 B」）。</span>
  </footer>
</div>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</main>
</body>
</html>
"""
    out = OUT / "08-全新概念.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html))


if __name__ == "__main__":
    build()
