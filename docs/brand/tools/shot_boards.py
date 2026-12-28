#!/usr/bin/env python3
"""把 5 块规范板 HTML 截图成 1600×1200 预览 PNG（等待 CDN 字体真正 loaded）。"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BOARDS = ROOT / "boards"
PREVIEW = BOARDS / "preview"
PREVIEW.mkdir(parents=True, exist_ok=True)
EDGE = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
NAMES = ["01-主标", "02-图形标", "03-组合与变体", "04-使用规范", "05-应用"]


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE, headless=True)
        ctx = browser.new_context(viewport={"width": 1600, "height": 1200}, device_scale_factor=1)
        page = ctx.new_page()
        for name in NAMES:
            page.goto((BOARDS / f"{name}.html").as_uri(), wait_until="domcontentloaded", timeout=120000)
            page.wait_for_timeout(300)
            page.wait_for_function("document.fonts.status === 'loaded'", timeout=240000)
            page.wait_for_timeout(700)
            out = PREVIEW / f"{name}.png"
            page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": 1600, "height": 1200})
            print("shot", out.name)
        browser.close()


if __name__ == "__main__":
    main()
