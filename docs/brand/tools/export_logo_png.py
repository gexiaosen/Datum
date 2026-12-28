#!/usr/bin/env python3
"""把 assets/svg 的 v3 双郭矢量母版导出为透明底 PNG（Chromium，omit_background），
并生成 App 图标展示图与社交预览图。输出：docs/brand/assets/png/
"""
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "assets" / "svg"
PNG_DIR = ROOT / "assets" / "png"
TMP = Path("/tmp/datum-logo-export-v3")
PNG_DIR.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
EDGE = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"

FONT_SHS = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/source-han-sans-sc-vf/source-han-sans-sc-vf.otf"
FONT_M600 = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/montserrat/montserrat-semi-bold.ttf"

CINNABAR = "#B33A2B"
PAPER = "#F6F1E7"

# 名称 → (svg 文件, 输出宽, 模式)
JOBS = [
    ("datum-symbol-2048.png", "datum-symbol.svg", 2048, "viewbox"),
    ("datum-symbol-paper-2048.png", "datum-symbol-paper.svg", 2048, "viewbox"),
    ("datum-symbol-small-512.png", "datum-symbol-small.svg", 512, "viewbox"),
    ("datum-symbol-small-paper-512.png", "datum-symbol-small-paper.svg", 512, "viewbox"),
    ("datum-coin-emblem-2048.png", "datum-coin-emblem.svg", 2048, "viewbox"),
    ("datum-coin-emblem-paper-2048.png", "datum-coin-emblem-paper.svg", 2048, "viewbox"),
    ("datum-lockup-horizontal-2048.png", "datum-lockup-horizontal.svg", 2048, "viewbox"),
    ("datum-lockup-horizontal-paper-2048.png", "datum-lockup-horizontal-paper.svg", 2048, "viewbox"),
    ("datum-lockup-stacked-1024.png", "datum-lockup-stacked.svg", 1024, "viewbox"),
    ("datum-lockup-stacked-paper-1024.png", "datum-lockup-stacked-paper.svg", 1024, "viewbox"),
    ("datum-wordmark-2048.png", "datum-wordmark.svg", 2048, "viewbox"),
    ("datum-wordmark-paper-2048.png", "datum-wordmark-paper.svg", 2048, "viewbox"),
    ("datum-tile-1024.png", "datum-tile.svg", 1024, "tile-1024"),
]


def svg_parts(svg_name):
    svg = (SVG_DIR / svg_name).read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', svg).group(1)
    x, y, w, h = [float(v) for v in vb.split()]
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return x, y, w, h, inner


def page_shell(body, width, height, extra_css=""):
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
            f'html,body{{margin:0;padding:0;width:{width}px;height:{height}px;background:transparent;overflow:hidden;}}'
            f'svg{{display:block}}{extra_css}</style></head><body>{body}</body></html>')


def viewbox_html(svg_name, width, height):
    x, y, w, h, inner = svg_parts(svg_name)
    body = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="{x:g} {y:g} {w:g} {h:g}">{inner}</svg>')
    return page_shell(body, width, height)


def tile_html(width, height, shadow=False):
    x, y, w, h, inner = svg_parts("datum-tile.svg")
    flt = ""
    if shadow:
        s = width / 1024.0
        flt = (f'filter:drop-shadow(0 {28 * s:.2f}px {30 * s:.2f}px rgba(80,22,14,.30)) '
               f'drop-shadow(0 {3 * s:.2f}px {6 * s:.2f}px rgba(80,22,14,.12));')
    body = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="{x:g} {y:g} {w:g} {h:g}" style="{flt}">{inner}</svg>')
    return page_shell(body, width, height)


def appicon_html(size=1024):
    return tile_html(size, size, shadow=True)


def social_html(width=1200, height=600):
    x, y, w, h, inner = svg_parts("datum-lockup-horizontal-paper.svg")
    lock_w = 780.0
    lock_h = lock_w * h / w
    top = (height - lock_h) / 2 - 20
    lock = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lock_w:.1f}" height="{lock_h:.1f}" '
            f'viewBox="{x:g} {y:g} {w:g} {h:g}" style="display:block;margin:0 auto;">{inner}</svg>')
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:'Source Han Sans SC VF';src:url('{FONT_SHS}') format('opentype');font-weight:250 900;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M600}') format('truetype');font-weight:600;}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{width}px;height:{height}px;background:{CINNABAR};overflow:hidden;}}
.wrap{{position:relative;width:{width}px;height:{height}px;background:{CINNABAR};}}
.lock{{position:absolute;left:{(width - lock_w) / 2:.1f}px;top:{top:.1f}px;}}
.desc{{position:absolute;left:0;top:{top + lock_h + 48:.1f}px;width:{width}px;text-align:center;
  font-family:'Source Han Sans SC VF',sans-serif;font-weight:400;font-size:28px;letter-spacing:.22em;color:rgba(246,241,231,.78);}}
.mark{{position:absolute;left:56px;top:44px;font-family:'Montserrat',sans-serif;font-weight:600;font-size:15px;
  letter-spacing:.24em;color:rgba(246,241,231,.72);}}
.rule{{position:absolute;left:56px;top:80px;width:44px;height:2px;background:rgba(246,241,231,.45);}}
</style></head><body><div class="wrap">
  <div class="mark">DATUM — 方孔盘</div>
  <div class="rule"></div>
  <div class="lock">{lock}</div>
  <div class="desc">市场观察与 ETF 轮动工作台</div>
</div></body></html>'''


def main():
    jobs = []
    for out_name, svg_name, width, mode in JOBS:
        if mode == "tile-1024":
            html_text, w, h = tile_html(width, width, shadow=False), width, width
        else:
            _, _, vw, vh, _ = svg_parts(svg_name)
            h = int(round(width * vh / vw))
            html_text, w, h = viewbox_html(svg_name, width, h), width, h
        jobs.append((out_name, html_text, w, h, True))
    jobs.append(("datum-appicon-1024.png", appicon_html(1024), 1024, 1024, True))
    jobs.append(("datum-social-preview-1200x600.png", social_html(1200, 600), 1200, 600, False))

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE, headless=True)
        for out_name, html_text, w, h, transparent in jobs:
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            if out_name.startswith("datum-social-preview"):
                page.set_content(html_text, wait_until="domcontentloaded", timeout=120000)
                page.evaluate("() => document.fonts.ready.then(() => true)")
                page.wait_for_timeout(900)
            else:
                html_path = TMP / (out_name + ".html")
                html_path.write_text(html_text, encoding="utf-8")
                page.goto(html_path.as_uri())
                page.wait_for_timeout(120)
            out = PNG_DIR / out_name
            page.screenshot(path=str(out), omit_background=transparent,
                            clip={"x": 0, "y": 0, "width": w, "height": h})
            page.close()
            print("wrote", out_name, w, "x", h)
        browser.close()


if __name__ == "__main__":
    main()