#!/usr/bin/env python3
"""Datum · 定盘 Logo 矢量母版生成器（v3 · 方孔盘 / 双郭）。

标准图形标「双郭」：外圆内方，一块实心圆盘上刻出外郭与内郭，中心方孔。
大尺寸品牌章「定盘钱」：双郭 + 内外郭线更细 + 上「定」下「盘」铭文。
标准色仅两色：朱砂 #B33A2B、纸白 #F6F1E7。

字标：Datum = Montserrat Bold（字距 −2.6）；定盘 = 思源宋体 SemiBold（44 号，字距 +4）。
字体均为 SIL Open Font License，存于 docs/brand/fonts。

输出：assets/svg/*.svg
用法： python3 docs/brand/tools/build_logo_assets.py
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.misc.transform import Transform

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "assets" / "svg"
FONT_EN = ROOT / "fonts" / "montserrat-bold.ttf"
FONT_ZH = ROOT / "fonts" / "source-han-serif-cn-semi-bold.otf"

CINNABAR = "#B33A2B"
PAPER = "#F6F1E7"

# ── 字标参数（100 字号基准） ───────────────────────────────────────────────
FS = 100.0
EN_TRACK = -2.6
ZH_RATIO = 0.44
ZH_SIZE = FS * ZH_RATIO
ZH_TRACK = 4.0
GAP1_INK = 30.0          # 图形标右缘 → Datum 墨迹左缘
GAP2_INK = 22.0          # Datum 墨迹右缘 → 定盘墨迹左缘
SYM_LOCK_H = 72.0        # 横向主标中图形标高度（96 画布）
GAP_STACK_SYM = 26.0     # 竖向组合：图形标底 → Datum 大写顶
GAP_STACK_ZH = 22.0      # 竖向组合：Datum 基线 → 定盘字身顶

# ── 双郭几何（96 × 96 基准画布） ──────────────────────────────────────────
DISC_R = 43.0            # 外轮廓 Ø86
RIM_R_OUT = 38.2         # 外郭外沿（中心线 r37.2，线宽 2）
RIM_R_IN = 36.2
FRAME_OUT = (30.7, 34.6, 3.5)   # 内郭外沿：x/y 30.7，边长 34.6，圆角 3.5
FRAME_IN = (32.9, 30.2, 1.3)    # 内郭内沿：x/y 32.9，边长 30.2，圆角 1.3
HOLE = (37.0, 22.0, 1.6)        # 方孔：x/y 37，边长 22，圆角 1.6
SMALL_HOLE = (35.0, 26.0, 2.0)  # 极简版方孔：x/y 35，边长 26，圆角 2
SMALL_MAX = 24

# ── 定盘钱（品牌章）几何 ──────────────────────────────────────────────────
EM_RIM_R = 38.4
EM_RIM_W = 1.8
EM_FRAME = (36.4, 23.2, 2.0)
EM_HOLE = (41.0, 14.0, 1.2)
EM_GLYPH_H = 16.5
EM_GLYPH_Y = (23.4, 72.6)

# ── App 图标底板（256 画布） ───────────────────────────────────────────────
TILE_CARD = (25.0, 25.0, 206.0, 206.0, 54.0)
TILE_COIN_H = 140.0

_font_cache = {}


def _font(path):
    if path not in _font_cache:
        f = TTFont(path)
        _font_cache[path] = (f, f.getBestCmap(), f["hmtx"], f.getGlyphSet(), f["head"].unitsPerEm)
    return _font_cache[path]


def text_block(font_path, text, size, tracking):
    """返回 (path_d, ink_bbox, advance_width_without_trailing_tracking)。"""
    f, cmap, hmtx, glyphs, upm = _font(font_path)
    s = size / upm
    cur = 0.0
    parts = []
    bp = BoundsPen(glyphs)
    for i, ch in enumerate(text):
        g = cmap[ord(ch)]
        svg_pen = SVGPathPen(glyphs)
        glyphs[g].draw(TransformPen(svg_pen, Transform(s, 0, 0, -s, cur, 0)))
        glyphs[g].draw(TransformPen(bp, Transform(s, 0, 0, -s, cur, 0)))
        parts.append(svg_pen.getCommands())
        cur += hmtx[g][0] * s
        if i != len(text) - 1:
            cur += tracking
    return " ".join(parts), bp.bounds, cur


# ── 路径工具 ──────────────────────────────────────────────────────────────
def circle_d(cx, cy, r):
    return (f"M{cx - r:.2f} {cy:.2f} A{r:.2f} {r:.2f} 0 1 0 {cx + r:.2f} {cy:.2f} "
            f"A{r:.2f} {r:.2f} 0 1 0 {cx - r:.2f} {cy:.2f} Z")


def rrect_d(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    return (f"M{x + r:.2f} {y:.2f} H{x + w - r:.2f} A{r:.2f} {r:.2f} 0 0 1 {x + w:.2f} {y + r:.2f} "
            f"V{y + h - r:.2f} A{r:.2f} {r:.2f} 0 0 1 {x + w - r:.2f} {y + h:.2f} "
            f"H{x + r:.2f} A{r:.2f} {r:.2f} 0 0 1 {x:.2f} {y + h - r:.2f} "
            f"V{y + r:.2f} A{r:.2f} {r:.2f} 0 0 1 {x + r:.2f} {y:.2f} Z")


def symbol_cutout_d(small=False):
    """双郭（或极简）真镂空复合路径（evenodd），镂空处透明。"""
    if small:
        hx, hs, hr = SMALL_HOLE
        return " ".join([circle_d(48, 48, DISC_R), rrect_d(hx, hx, hs, hs, hr)])
    fx, fw, fr = FRAME_OUT
    ix, iw, ir = FRAME_IN
    hx, hs, hr = HOLE
    return " ".join([
        circle_d(48, 48, DISC_R),
        circle_d(48, 48, RIM_R_OUT), circle_d(48, 48, RIM_R_IN),
        rrect_d(fx, fx, fw, fw, fr), rrect_d(ix, ix, iw, iw, ir),
        rrect_d(hx, hx, hs, hs, hr),
    ])


_GLYPH = {}
for _ch in ("定", "盘"):
    _GLYPH[_ch] = text_block(FONT_ZH, _ch, 100.0, 0.0)


def glyph_in_box(ch, size, cx, cy):
    d, box, _ = _GLYPH[ch]
    minx, miny, maxx, maxy = box
    s = size / (maxy - miny)
    tx = cx - (minx + maxx) / 2 * s
    ty = cy - (miny + maxy) / 2 * s
    return f'<path transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})" d="{d}"/>'


# ── 图形标（96 × 96） ─────────────────────────────────────────────────────
def symbol_markup(fg, bg=None, small=False):
    """双郭 / 极简图形标。bg=None 输出真镂空 evenodd 路径；否则用 bg 色填充镂空。"""
    if bg is None:
        return f'<path fill="{fg}" fill-rule="evenodd" d="{symbol_cutout_d(small)}"/>'
    if small:
        hx, hs, hr = SMALL_HOLE
        return (f'<circle cx="48" cy="48" r="{DISC_R:g}" fill="{fg}"/>'
                f'<rect x="{hx:g}" y="{hx:g}" width="{hs:g}" height="{hs:g}" rx="{hr:g}" fill="{bg}"/>')
    fx, fw, fr = FRAME_OUT
    hx, hs, hr = HOLE
    return (f'<circle cx="48" cy="48" r="{DISC_R:g}" fill="{fg}"/>'
            f'<circle cx="48" cy="48" r="37.2" fill="none" stroke="{bg}" stroke-width="2"/>'
            f'<rect x="31.8" y="31.8" width="32.4" height="32.4" rx="2.4" fill="none" stroke="{bg}" stroke-width="2.2"/>'
            f'<rect x="{hx:g}" y="{hx:g}" width="{hs:g}" height="{hs:g}" rx="{hr:g}" fill="{bg}"/>')


def symbol_svg(fg=CINNABAR, bg=None, small=False):
    label = "Datum 定盘图形标 · 双郭（小尺寸极简版）" if small else "Datum 定盘图形标 · 双郭"
    inner = symbol_markup(fg, bg, small)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" '
            f'role="img" aria-label="{label}">\n{inner}\n</svg>\n')


def emblem_inner(fg, bg):
    """定盘钱：双郭 + 上「定」下「盘」铭文（大尺寸品牌章）。"""
    fx, fw, fr = EM_FRAME
    hx, hs, hr = EM_HOLE
    return (f'<circle cx="48" cy="48" r="{DISC_R:g}" fill="{fg}"/>'
            f'<circle cx="48" cy="48" r="{EM_RIM_R:g}" fill="none" stroke="{bg}" stroke-width="{EM_RIM_W:g}"/>'
            f'<rect x="{fx:g}" y="{fx:g}" width="{fw:g}" height="{fw:g}" rx="{fr:g}" fill="none" '
            f'stroke="{bg}" stroke-width="1.8"/>'
            f'<rect x="{hx:g}" y="{hx:g}" width="{hs:g}" height="{hs:g}" rx="{hr:g}" fill="{bg}"/>'
            f'<g fill="{bg}">{glyph_in_box("定", EM_GLYPH_H, 48, EM_GLYPH_Y[0])}'
            f'{glyph_in_box("盘", EM_GLYPH_H, 48, EM_GLYPH_Y[1])}</g>')


def emblem_svg(fg=CINNABAR, bg=PAPER):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" '
            f'role="img" aria-label="Datum 定盘品牌章 · 定盘钱">\n{emblem_inner(fg, bg)}\n</svg>\n')


def symbol_at(height, left, top, fg, bg=None, small=False):
    s = height / 96.0
    markup = (f'<g transform="translate({left:.2f} {top:.2f}) scale({s:.6f})">'
              f'{symbol_markup(fg, bg, small)}</g>')
    return markup, (left, top, left + height, top + height)


# ── 字标与组合 ─────────────────────────────────────────────────────────────
_en_d, _en_box, _en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
_zh_d, _zh_box, _zh_w = text_block(FONT_ZH, "定盘", ZH_SIZE, ZH_TRACK)
CAP_C = _en_box[1] / 2


def wordmark(fg=CINNABAR):
    zh_x = _en_box[2] + GAP2_INK - _zh_box[0]
    parts = [f'<path d="{_en_d}"/>', f'<path transform="translate({zh_x:.2f} 0)" d="{_zh_d}"/>']
    box = (_en_box[0], min(_en_box[1], _zh_box[1]), zh_x + _zh_box[2], max(_en_box[3], _zh_box[3]))
    return parts, box, fg


def lockup_horizontal(fg=CINNABAR, bg=None):
    """横向主标：双郭 + Datum 定盘。bg=None 时图形标镂空透明。"""
    mh = SYM_LOCK_H
    top = CAP_C - mh / 2
    mark, _ = symbol_at(mh, 0.0, top, fg, bg)
    en_x = mh + GAP1_INK - _en_box[0]
    zh_x = en_x + _en_box[2] + GAP2_INK - _zh_box[0]
    parts = [mark,
             f'<path transform="translate({en_x:.2f} 0)" d="{_en_d}"/>',
             f'<path transform="translate({zh_x:.2f} 0)" d="{_zh_d}"/>']
    box = (0.0, min(top, _en_box[1], _zh_box[1]), zh_x + _zh_box[2],
           max(top + mh, _en_box[3], _zh_box[3]))
    return parts, box, fg


def lockup_stacked(fg=CINNABAR, bg=None):
    """竖向组合：双郭居中置顶，下接 Datum 与 定盘。"""
    mh = 72.0
    cx = (_en_box[0] + _en_box[2]) / 2
    top = _en_box[1] - GAP_STACK_SYM - mh
    mark, _ = symbol_at(mh, cx - mh / 2, top, fg, bg)
    zh_x = cx - (_zh_box[0] + _zh_box[2]) / 2
    zh_baseline = GAP_STACK_ZH - _zh_box[1]
    parts = [mark,
             f'<path d="{_en_d}"/>',
             f'<path transform="translate({zh_x:.2f} {zh_baseline:.2f})" d="{_zh_d}"/>']
    box = (min(0.0, cx - mh / 2, zh_x + _zh_box[0]), min(top, _en_box[1]),
           max(_en_w, cx + mh / 2, zh_x + _zh_box[2]), zh_baseline + _zh_box[3])
    return parts, box, fg


def make_svg(parts, box, fg):
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    vb = f"{minx:.2f} {miny:.2f} {w:.2f} {h:.2f}"
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w:.2f}" '
            f'height="{h:.2f}" role="img" aria-label="Datum 定盘">\n'
            f'<g fill="{fg}">\n{body}\n</g>\n</svg>\n')


def tile_svg():
    """App 图标底板：朱砂圆角方 + 纸白双郭（256 画布，卡片 206 / 圆角 54）。"""
    x0, y0, cw, ch, cr = TILE_CARD
    s = TILE_COIN_H / 96.0
    left = 128 - TILE_COIN_H / 2
    top = 128 - TILE_COIN_H / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
            'role="img" aria-label="Datum 定盘 App 图标底板">\n'
            f'<rect x="{x0:g}" y="{y0:g}" width="{cw:g}" height="{ch:g}" rx="{cr:g}" fill="{CINNABAR}"/>\n'
            f'<g transform="translate({left:.2f} {top:.2f}) scale({s:.6f})">'
            f'{symbol_markup(PAPER, CINNABAR)}</g>\n</svg>\n')


def main():
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    jobs = {}
    jobs["datum-symbol.svg"] = symbol_svg(CINNABAR)
    jobs["datum-symbol-paper.svg"] = symbol_svg(PAPER)
    jobs["datum-symbol-small.svg"] = symbol_svg(CINNABAR, small=True)
    jobs["datum-symbol-small-paper.svg"] = symbol_svg(PAPER, small=True)
    jobs["datum-coin-emblem.svg"] = emblem_svg(CINNABAR, PAPER)
    jobs["datum-coin-emblem-paper.svg"] = emblem_svg(PAPER, CINNABAR)
    jobs["datum-wordmark.svg"] = make_svg(*wordmark(CINNABAR))
    jobs["datum-wordmark-paper.svg"] = make_svg(*wordmark(PAPER))
    jobs["datum-lockup-horizontal.svg"] = make_svg(*lockup_horizontal(CINNABAR))
    jobs["datum-lockup-horizontal-paper.svg"] = make_svg(*lockup_horizontal(PAPER, CINNABAR))
    jobs["datum-lockup-stacked.svg"] = make_svg(*lockup_stacked(CINNABAR))
    jobs["datum-lockup-stacked-paper.svg"] = make_svg(*lockup_stacked(PAPER, CINNABAR))
    jobs["datum-tile.svg"] = tile_svg()

    for name, content in jobs.items():
        (SVG_DIR / name).write_text(content, encoding="utf-8")
        print("wrote", name, len(content))

    for label, fn in (("horizontal", lockup_horizontal), ("stacked", lockup_stacked), ("wordmark", wordmark)):
        parts, box, fg = fn(CINNABAR)
        print(f"{label:10s} bbox", tuple(round(v, 2) for v in box),
              "size", round(box[2] - box[0], 2), "x", round(box[3] - box[1], 2))


if __name__ == "__main__":
    main()