#!/usr/bin/env python3
"""Datum · 定盘 Logo 矢量母版生成器。

母版来源：App 图标确认版 `AppIcon.png` 的箭头 24 点轮廓（见 DatumApp/Tools/gen_app_icon.swift）。
字标：Datum = Montserrat Bold（微调字距）；定盘 = 思源宋体 SemiBold（微调字距）。
两种字体均为 SIL Open Font License，文件存于 docs/brand/fonts。

输出：
  assets/svg/*.svg  —— 纯路径矢量，无外部字体依赖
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

# 确认版 App 图标箭头轮廓（256 画布坐标）
ARROW = [(185, 61), (192, 61), (199, 68), (199, 129), (187, 132), (181, 127),
         (178, 105), (146, 148), (136, 150), (111, 143), (76, 191), (69, 196),
         (61, 195), (56, 189), (56, 181), (97, 124), (111, 120), (134, 127),
         (160, 92), (138, 96), (130, 89), (131, 79), (141, 73), (184, 62)]
AW, AH = 199 - 56, 196 - 61          # 箭头外接框 143 × 135
ARROW_PATH = "M" + " L".join(f"{x} {y}" for x, y in ARROW) + " Z"

# 字标参数（100 字号基准）
FS = 100.0
EN_TRACK = -2.6
ZH_RATIO = 0.44
ZH_TRACK = 4.0
ZH_TRACK_STACK = 6.0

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


def arrow_at(height, cx, top):
    """箭头外接框高度 height，水平中心 cx，顶边 top。"""
    aw = height * AW / AH
    sx = aw / AW
    sy = height / AH
    ax = cx - aw / 2 - 56 * sx
    ay = top - 61 * sy
    return (f'<path transform="translate({ax:.3f} {ay:.3f}) scale({sx:.5f} {sy:.5f})" '
            f'd="{ARROW_PATH}"/>' if False else
            f'<path transform="translate({ax:.2f} {ay:.2f}) scale({sx:.5f} {sy:.5f})" d="{ARROW_PATH}"/>')


def lockup_horizontal(color=INK):
    """横向主标：箭头 + Datum + 定盘，基线 y=0。"""
    ah = 96.0
    top = -74.0
    aw = ah * AW / AH
    arrow = arrow_at(ah, aw / 2, top)
    en_d, en_box, en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
    gap1, gap2 = 26.0, 20.0
    zh_size = FS * ZH_RATIO
    zh_d, zh_box, zh_w = text_block(FONT_ZH, "定盘", zh_size, ZH_TRACK)
    en_x = aw + gap1
    zh_x = en_x + en_w + gap2
    parts = [
        arrow,
        f'<path transform="translate({en_x:.2f} 0)" d="{en_d}"/>',
        f'<path transform="translate({zh_x:.2f} 0)" d="{zh_d}"/>',
    ]
    minx, miny = 0.0, min(top, en_box[1])
    maxx, maxy = zh_x + zh_w, max(top + ah, en_box[3], zh_box[3])
    return parts, (minx, miny, maxx, maxy)


def lockup_stacked(color=INK):
    """竖向组合：箭头居中，Datum，定盘。基线 y=0 为 Datum 基线。"""
    ah = 96.0
    en_d, en_box, en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
    zh_size = FS * ZH_RATIO
    zh_d, zh_box, zh_w = text_block(FONT_ZH, "定盘", zh_size, ZH_TRACK_STACK)
    gap_a, gap_z = 26.0, 20.0
    cap_top = en_box[1]                       # ≈ -70
    arrow_top = cap_top - gap_a - ah
    arrow = arrow_at(ah, en_w / 2, arrow_top)
    zh_x = (en_w - zh_w) / 2
    zh_baseline = gap_z + (-zh_box[1])        # 让「定盘」字身顶边离开基线 gap_z
    parts = [
        arrow,
        f'<path d="{en_d}"/>',
        f'<path transform="translate({zh_x:.2f} {zh_baseline:.2f})" d="{zh_d}"/>',
    ]
    minx = min(0.0, arrow_x_left(ah, en_w / 2), zh_x)
    maxx = max(en_w, arrow_x_right(ah, en_w / 2), zh_x + zh_w)
    miny = min(arrow_top, en_box[1])
    maxy = max(zh_baseline + zh_box[3], en_box[3])
    return parts, (minx, miny, maxx, maxy)


def arrow_x_left(height, cx):
    return cx - height * AW / AH / 2


def arrow_x_right(height, cx):
    return cx + height * AW / AH / 2


def wordmark(color=INK):
    """纯字标：Datum 定盘（无图形）。"""
    en_d, en_box, en_w = text_block(FONT_EN, "Datum", FS, EN_TRACK)
    zh_d, zh_box, zh_w = text_block(FONT_ZH, "定盘", FS * ZH_RATIO, ZH_TRACK)
    zh_x = en_w + 20.0
    parts = [f'<path d="{en_d}"/>', f'<path transform="translate({zh_x:.2f} 0)" d="{zh_d}"/>']
    box = (0.0, min(en_box[1], zh_box[1]), zh_x + zh_w, max(en_box[3], zh_box[3]))
    return parts, box


def make_svg(parts, box, color, pad_ratio=0.0):
    minx, miny, maxx, maxy = box
    w, h = maxx - minx, maxy - miny
    pad = pad_ratio * max(w, h)
    vb = f"{minx - pad:.2f} {miny - pad:.2f} {w + 2 * pad:.2f} {h + 2 * pad:.2f}"
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w + 2 * pad:.2f}" '
            f'height="{h + 2 * pad:.2f}" role="img" aria-label="Datum 定盘">\n'
            f'<g fill="{color}">\n{body}\n</g>\n</svg>\n')


def symbol_svg(color):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {AW} {AH}" width="{AW}" height="{AH}" '
            f'role="img" aria-label="Datum 定盘图形标">\n'
            f'<path fill="{color}" d="{ARROW_PATH}"/>\n</svg>\n')


def tile_svg():
    """App 图标 / 头像底板：圆角白卡 + 纯黑箭头（沿用确认版 App 图标的卡形与位置）。"""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
            'role="img" aria-label="Datum 定盘 App 图标">\n'
            '<rect x="25" y="25" width="206" height="206" rx="54" ry="54" fill="#FFFFFF"/>\n'
            f'<path fill="#000000" d="{ARROW_PATH}"/>\n</svg>\n')


def main():
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    jobs = {}
    parts, box = lockup_horizontal()
    jobs["datum-lockup-horizontal.svg"] = make_svg(parts, box, INK)
    jobs["datum-lockup-horizontal-white.svg"] = make_svg(parts, box, PAPER)
    parts, box = lockup_stacked()
    jobs["datum-lockup-stacked.svg"] = make_svg(parts, box, INK)
    jobs["datum-lockup-stacked-white.svg"] = make_svg(parts, box, PAPER)
    parts, box = wordmark()
    jobs["datum-wordmark.svg"] = make_svg(parts, box, INK)
    jobs["datum-wordmark-white.svg"] = make_svg(parts, box, PAPER)
    jobs["datum-symbol.svg"] = symbol_svg(INK)
    jobs["datum-symbol-white.svg"] = symbol_svg(PAPER)
    jobs["datum-tile.svg"] = tile_svg()

    for name, content in jobs.items():
        (SVG_DIR / name).write_text(content, encoding="utf-8")
        print("wrote", name, len(content))

    # 打印关键尺寸，供规范板引用
    for label, fn in (("horizontal", lockup_horizontal), ("stacked", lockup_stacked), ("wordmark", wordmark)):
        _, b = fn()
        print(label, "bbox", tuple(round(v, 2) for v in b), "size", round(b[2] - b[0], 2), "x", round(b[3] - b[1], 2))


if __name__ == "__main__":
    main()