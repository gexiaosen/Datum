#!/usr/bin/env python3
"""把 assets/svg 的矢量母版导出为透明底 PNG（Chromium，omit_background），
并生成 App 图标展示图（带轻拟物投影）与社交预览图。
输出：docs/brand/assets/png/
"""
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "assets" / "svg"
PNG_DIR = ROOT / "assets" / "png"
TMP = Path("/tmp/datum-logo-export")
PNG_DIR.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
EDGE = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"

FONT_SHS = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/source-han-sans-sc-vf/source-han-sans-sc-vf.otf"
FONT_M600 = "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao/infinite-canvas/fonts/v1/montserrat/montserrat-semi-bold.ttf"

# 名称 → (svg 文件, 输出宽, 模式)
#   模式 viewbox   ：按 SVG 原始 viewBox 比例导出
#   模式 tile-1024 ：256 画布 App 图标底板按 1024 导出
JOBS = [
    ("datum-symbol-2048.png", "datum-symbol.svg", 2048, "viewbox"),
    ("datum-symbol-white-2048.png", "datum-symbol-white.svg", 2048, "viewbox"),
    ("datum-symbol-small-512.png", "datum-symbol-small.svg", 512, "viewbox"),
    ("datum-lockup-horizontal-2048.png", "datum-lockup-horizontal.svg", 2048, "viewbox"),
    ("datum-lockup-horizontal-white-2048.png", "datum-lockup-horizontal-white.svg", 2048, "viewbox"),
    ("datum-lockup-stacked-1024.png", "datum-lockup-stacked.svg", 1024, "viewbox"),
    ("datum-lockup-stacked-white-1024.png", "datum-lockup-stacked-white.svg", 1024, "viewbox"),
    ("datum-wordmark-2048.png", "datum-wordmark.svg", 2048, "viewbox"),
    ("datum-wordmark-white-2048.png", "datum-wordmark-white.svg", 2048, "viewbox"),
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
        # 轻拟物投影只在展示图里出现，不写进平面母版
        s = width / 1024.0
        flt = (f'filter:drop-shadow(0 {26 * s:.2f}px {26 * s:.2f}px rgba(0,0,0,.20)) '
               f'drop-shadow(0 {3 * s:.2f}px {6 * s:.2f}px rgba(0,0,0,.08));')
    body = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="{x:g} {y:g} {w:g} {h:g}" style="{flt}">{inner}</svg>')
    return page_shell(body, width, height)


def appicon_html(size=1024):
    return tile_html(size, size, shadow=True)


def social_html(width=1200, height=600):
    x, y, w, h, inner = svg_parts("datum-lockup-horizontal.svg")
    lock_w = 760.0
    lock_h = lock_w * h / w
    top = (height - lock_h) / 2 - 24
    lock = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lock_w:.1f}" height="{lock_h:.1f}" '
            f'viewBox="{x:g} {y:g} {w:g} {h:g}" style="display:block;margin:0 auto;">{inner}</svg>')
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:'Source Han Sans SC VF';src:url('{FONT_SHS}') format('opentype');font-weight:250 900;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M600}') format('truetype');font-weight:600;}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{width}px;height:{height}px;background:#FFFFFF;overflow:hidden;}}
.wrap{{position:relative;width:{width}px;height:{height}px;background:#FFFFFF;}}
.lock{{position:absolute;left:{(width - lock_w) / 2:.1f}px;top:{top:.1f}px;}}
.desc{{position:absolute;left:0;top:{top + lock_h + 46:.1f}px;width:{width}px;text-align:center;
  font-family:'Source Han Sans SC VF',sans-serif;font-weight:400;font-size:30px;letter-spacing:.20em;color:#6E6E73;}}
.mark{{position:absolute;left:56px;top:44px;font-family:'Montserrat',sans-serif;font-weight:600;font-size:16px;
  letter-spacing:.22em;color:#6E6E73;}}
</style></head><body><div class="wrap">
  <div class="mark">DATUM — 定盘星</div>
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
                page.set_content(html_text, wait_until="networkidle")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(700)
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