#!/usr/bin/env python3
"""Datum · 定盘 Logo 矢量母版生成器（v2 · 定盘星）。

图形标「定盘星」：2:1 圆端水准管，中央气泡夹在两条刻度线正中。
取自「定盘星」（杆秤秤杆上的零位星点），同时是水准泡的读数方式：
气泡居中，管即水平；零点既定，盘面才有基准。

字标：Datum = Montserrat Bold（微调字距）；定盘 = 思源宋体 SemiBold（微调字距）。
两种字体均为 SIL Open Font License，文件存于 docs/brand/fonts。

输出：
  assets/svg/*.svg  —— 纯矢量，无外部字体依赖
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

INK = "#000000"
PAPER = "#FFFFFF"

# ── 定盘星几何（基准画布 96 × 48，外框 2 : 1） ─────────────────────────────
SYM_W, SYM_H = 96.0, 48.0
WALL = 9.0                 # 管壁（外框 96×48 的 3/16 H）
BUBBLE_R = 9.5             # 气泡半径（直径 Ø19）
TICK_X = 30.5              # 左右刻度线中心 x（65.5 对称）
TICK_Y0, TICK_Y1 = 15.0, 33.0   # 刻度线 y 跨度（线长 18，圆端后 20.25）
TICK_W = 4.5

# 小尺寸简化版（≤20 px）：去掉刻度线，加粗管壁与气泡
SMALL_WALL = 9.5
SMALL_BUBBLE_R = 10.0

# ── 字标参数（100 字号基准） ───────────────────────────────────────────────
FS = 100.0
EN_TRACK = -2.6
ZH_RATIO = 0.44
ZH_SIZE = FS * ZH_RATIO
ZH_TRACK = 4.0
ZH_TRACK_STACK = 6.0

SYM_LOCK_H = 76.0          # 横向主标中图形标高度（Datum 100 号字，大写高约 70）
GAP1_INK = 30.0            # 图形标右缘 → D 墨迹左缘
GAP2_INK = 22.0            # Datum 墨迹右缘 → 定盘墨迹左缘
GAP_STACK_SYM = 28.0       # 竖向组合：图形标底 → Datum 大写顶
GAP_STACK_ZH = 22.0        # 竖向组合：Datum 基线 → 定盘字身顶

# App 图标底板（256 画布，白卡 206 / 圆角 54，沿用确认版的卡形）
TILE_CARD = (25.0, 25.0, 206.0, 206.0, 54.0)
TILE_SYM_H = 80.0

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


# ── 图形标 ────────────────────────────────────────────────────────────────
def symbol_markup(color=INK, small=False):
    """定盘星在 96 × 48 基准坐标下的矢量标记。small=True 为 ≤20 px 简化版。"""
    if small:
        sw = SMALL_WALL
        x = sw / 2
        w = SYM_W - sw
        h = SYM_H - sw
        r = (SYM_H - sw) / 2
        return (f'<rect x="{x:g}" y="{x:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="none" '
                f'stroke="{color}" stroke-width="{sw:g}"/>'
                f'<circle cx="48" cy="24" r="{SMALL_BUBBLE_R:g}" fill="{color}"/>')
    cx = SYM_W / 2
    cy = SYM_H / 2
    half_inset = WALL / 2
    return (f'<rect x="{half_inset:g}" y="{half_inset:g}" width="{SYM_W - WALL:g}" height="{SYM_H - WALL:g}" '
            f'rx="{(SYM_H - WALL) / 2:g}" fill="none" stroke="{color}" stroke-width="{WALL:g}"/>'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="{BUBBLE_R:g}" fill="{color}"/>'
            f'<path d="M{TICK_X:g} {TICK_Y0:g}V{TICK_Y1:g} M{SYM_W - TICK_X:g} {TICK_Y0:g}V{TICK_Y1:g}" '
            f'fill="none" stroke="{color}" stroke-width="{TICK_W:g}" stroke-linecap="round"/>')


def symbol_svg(color=INK, small=False):
    label = "Datum 定盘图形标（小尺寸简化版）" if small else "Datum 定盘图形标 · 定盘星"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SYM_W:g} {SYM_H:g}" width="{SYM_W:g}" '
            f'height="{SYM_H:g}" role="img" aria-label="{label}">\n'
            f'{symbol_markup(color, small)}\n</svg>\n')


def symbol_at(height, left, top, color=INK, small=False):
    """在任意坐标系中放置图形标：返回 (markup, 外接框)。"""
    s = height / SYM_H
    w = SYM_W * s
    markup = (f'<g transform="translate({left:.2f} {top:.2f}) scale({s:.6f})">'
              f'{symbol_markup(color, small)}</g>')
    return markup, (left, top, left + w, top + height)


# ── 组合 ──────────────────────────────────────────────────────────────────
def lockup_horizontal(color=INK):
    """横向主标：定盘星 + Datum + 定盘；基线 y=0，图形标水平居中对齐大写高。"""
    en_d, en_box, en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
    zh_d, zh_box, zh_w = text_block(FONT_ZH, "定盘", ZH_SIZE, ZH_TRACK)
    cap_top = en_box[1]
    sym_w = SYM_LOCK_H * SYM_W / SYM_H
    sym_top = cap_top / 2 - SYM_LOCK_H / 2
    en_x = sym_w + GAP1_INK - en_box[0]
    zh_x = en_x + en_box[2] + GAP2_INK - zh_box[0]
    sym_svg, _ = symbol_at(SYM_LOCK_H, 0.0, sym_top, color)
    parts = [
        sym_svg,
        f'<path transform="translate({en_x:.2f} 0)" d="{en_d}"/>',
        f'<path transform="translate({zh_x:.2f} 0)" d="{zh_d}"/>',
    ]
    box = (0.0, min(sym_top, en_box[1], zh_box[1]),
           zh_x + zh_box[2], max(sym_top + SYM_LOCK_H, en_box[3], zh_box[3]))
    return parts, box


def lockup_stacked(color=INK):
    """竖向组合：定盘星居中，Datum，定盘；基线 y=0 为 Datum 基线。"""
    en_d, en_box, en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
    zh_d, zh_box, zh_w = text_block(FONT_ZH, "定盘", ZH_SIZE, ZH_TRACK_STACK)
    cx = (en_box[0] + en_box[2]) / 2
    sym_w = SYM_LOCK_H * SYM_W / SYM_H
    sym_top = en_box[1] - GAP_STACK_SYM - SYM_LOCK_H
    sym_svg, _ = symbol_at(SYM_LOCK_H, cx - sym_w / 2, sym_top, color)
    zh_x = cx - (zh_box[0] + zh_box[2]) / 2
    zh_baseline = GAP_STACK_ZH - zh_box[1]
    parts = [
        sym_svg,
        f'<path d="{en_d}"/>',
        f'<path transform="translate({zh_x:.2f} {zh_baseline:.2f})" d="{zh_d}"/>',
    ]
    box = (min(0.0, cx - sym_w / 2, zh_x + zh_box[0]), min(sym_top, en_box[1]),
           max(en_w, cx + sym_w / 2, zh_x + zh_box[2]), zh_baseline + zh_box[3])
    return parts, box


def wordmark(color=INK):
    """纯字标：Datum 定盘（无图形）。"""
    en_d, en_box, en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
    zh_d, zh_box, zh_w = text_block(FONT_ZH, "定盘", ZH_SIZE, ZH_TRACK)
    zh_x = en_box[2] + GAP2_INK - zh_box[0]
    parts = [f'<path d="{en_d}"/>', f'<path transform="translate({zh_x:.2f} 0)" d="{zh_d}"/>']
    box = (0.0, min(en_box[1], zh_box[1]), zh_x + zh_box[2], max(en_box[3], zh_box[3]))
    return parts, box


def make_svg(parts, box, color):
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    vb = f"{minx:.2f} {miny:.2f} {w:.2f} {h:.2f}"
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w:.2f}" '
            f'height="{h:.2f}" role="img" aria-label="Datum 定盘">\n'
            f'<g fill="{color}">\n{body}\n</g>\n</svg>\n')


def tile_svg():
    """App 图标底板：白色圆角卡 + 纯黑定盘星（符号高 80 / 宽 160，居中）。"""
    x0, y0, cw, ch, cr = TILE_CARD
    sym_w = TILE_SYM_H * SYM_W / SYM_H
    sx = x0 + (cw - sym_w) / 2
    sy = y0 + (ch - TILE_SYM_H) / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
            'role="img" aria-label="Datum 定盘 App 图标底板">\n'
            f'<rect x="{x0:g}" y="{y0:g}" width="{cw:g}" height="{ch:g}" rx="{cr:g}" fill="{PAPER}"/>\n'
            f'<g transform="translate({sx:.2f} {sy:.2f}) scale({TILE_SYM_H / SYM_H:.6f})">'
            f'{symbol_markup(INK)}</g>\n</svg>\n')


def main():
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    jobs = {}
    parts, box = lockup_horizontal(INK)
    jobs["datum-lockup-horizontal.svg"] = make_svg(parts, box, INK)
    parts, box = lockup_horizontal(PAPER)
    jobs["datum-lockup-horizontal-white.svg"] = make_svg(parts, box, PAPER)
    parts, box = lockup_stacked(INK)
    jobs["datum-lockup-stacked.svg"] = make_svg(parts, box, INK)
    parts, box = lockup_stacked(PAPER)
    jobs["datum-lockup-stacked-white.svg"] = make_svg(parts, box, PAPER)
    parts, box = wordmark(INK)
    jobs["datum-wordmark.svg"] = make_svg(parts, box, INK)
    parts, box = wordmark(PAPER)
    jobs["datum-wordmark-white.svg"] = make_svg(parts, box, PAPER)
    jobs["datum-symbol.svg"] = symbol_svg(INK)
    jobs["datum-symbol-white.svg"] = symbol_svg(PAPER)
    jobs["datum-symbol-small.svg"] = symbol_svg(INK, small=True)
    jobs["datum-symbol-small-white.svg"] = symbol_svg(PAPER, small=True)
    jobs["datum-tile.svg"] = tile_svg()

    for name, content in jobs.items():
        (SVG_DIR / name).write_text(content, encoding="utf-8")
        print("wrote", name, len(content))

    for label, fn in (("horizontal", lockup_horizontal), ("stacked", lockup_stacked), ("wordmark", wordmark)):
        for color_name, color in (("ink", INK), ("white", PAPER)):
            _, b = fn(color)
            print(f"{label:10s} {color_name:5s} bbox", tuple(round(v, 2) for v in b),
                  "size", round(b[2] - b[0], 2), "x", round(b[3] - b[1], 2))


if __name__ == "__main__":
    main()