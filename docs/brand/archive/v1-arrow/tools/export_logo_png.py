#!/usr/bin/env python3
"""把 assets/svg 的矢量母版导出为透明底 PNG（Chromium，omit_background）。"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "assets" / "svg"
PNG_DIR = ROOT / "assets" / "png"
TMP = Path("/tmp/datum-logo-export")
PNG_DIR.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
EDGE = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"

VIEWBOX = {
    "datum-lockup-horizontal.svg": "0 -74 590.69 96",
    "datum-lockup-horizontal-white.svg": "0 -74 590.69 96",
    "datum-lockup-stacked.svg": "0 -192 351 253.01",
    "datum-lockup-stacked-white.svg": "0 -192 351 253.01",
    "datum-wordmark.svg": "0 -70 463 73.74",
    "datum-wordmark-white.svg": "0 -70 463 73.74",
}

# name → (svg source, output width, output height)
JOBS = [
    ("datum-symbol-1024.png", "datum-symbol.svg", 1024, 1024, "square-symbol"),
    ("datum-symbol-white-1024.png", "datum-symbol-white.svg", 1024, 1024, "square-symbol"),
    ("datum-lockup-horizontal-2048.png", "datum-lockup-horizontal.svg", 2048, 333, "viewbox"),
    ("datum-lockup-horizontal-white-2048.png", "datum-lockup-horizontal-white.svg", 2048, 333, "viewbox"),
    ("datum-lockup-stacked-1024.png", "datum-lockup-stacked.svg", 1024, 738, "viewbox"),
    ("datum-wordmark-2048.png", "datum-wordmark.svg", 2048, 326, "viewbox"),
    ("datum-tile-1024.png", "datum-tile.svg", 1024, 1024, "viewbox-0-256"),
]


def html_for(svg_name, w, h, mode):
    svg = (SVG_DIR / svg_name).read_text(encoding="utf-8")
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    if mode == "square-symbol":
        # 箭头外接框 143×135 居中，占画布高度 74%
        aw = (0.74 * h) * 143 / 135
        s = (0.74 * h) / 135
        x = (w - aw) / 2 - 56 * s
        y = (h - 0.74 * h) / 2 - 61 * s
        return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;'
                f'background:transparent;}}svg{{display:block}}</style></head><body>'
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                f'<g transform="translate({x:.3f} {y:.3f}) scale({s:.5f})">{inner}</g></svg></body></html>')
    if mode == "viewbox-0-256":
        return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;'
                f'background:transparent;}}svg{{display:block}}</style></head><body>'
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 256 256">{inner}</svg></body></html>')
    vb = VIEWBOX[svg_name]
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;'
            f'background:transparent;}}svg{{display:block}}</style></head><body>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">{inner}</svg></body></html>')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE, headless=True)
        for out_name, svg_name, w, h, mode in JOBS:
            html = TMP / (out_name + ".html")
            html.write_text(html_for(svg_name, w, h, mode), encoding="utf-8")
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            page.goto(html.as_uri())
            page.wait_for_timeout(200)
            out = PNG_DIR / out_name
            page.screenshot(path=str(out), omit_background=True, clip={"x": 0, "y": 0, "width": w, "height": h})
            page.close()
            print("wrote", out_name, w, "x", h)
        browser.close()


if __name__ == "__main__":
    main()