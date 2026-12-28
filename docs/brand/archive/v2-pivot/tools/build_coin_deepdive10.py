#!/usr/bin/env python3
"""生成 Datum · 定盘「方孔盘」深化提案 10 号板：细节、色彩与应用（1600×1560）。

输出：docs/brand/boards/10-方孔盘-细节色彩与应用.html
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_coin_deepdive as B  # noqa: E402

OUT = HERE.parent / "boards"

ANATOMY_ITEMS = [
    ("1", "外郭", "OUTER RIM", "r 38.4 · 线宽 1.8，收住圆形轮廓。"),
    ("2", "内郭", "INNER RIM", "23.2 方 · 线宽 1.8，框定方孔。"),
    ("3", "方孔", "SQUARE HOLE", "14 × 14 · 圆角 1.2，定盘基准孔。"),
    ("4", "铭文", "INSCRIPTION", "「定」上「盘」下 · 字高 16.5，宋体。"),
]

COLORWAYS = [
    dict(name="玄墨 / 纸白", hex="玄墨 #161616 · 纸白 #F6F1E7", role="默认主标 · 基础界面与正文",
         field=B.PAPER, bg=B.PAPER, fg=B.INK, gold=False),
    dict(name="朱砂 / 纸白", hex="朱砂 #B33A2B · 纸白 #F6F1E7", role="品牌章 · 强调与重要节点",
         field=B.PAPER, bg=B.PAPER, fg=B.CINNABAR, gold=False),
    dict(name="鎏金 / 玄墨", hex="鎏金 #A9814A · 玄墨 #161616", role="发布主视觉 · 高端物料",
         field="radial-gradient(circle at 50% 42%, #2B251D 0%, #161616 72%)", bg=B.INK, fg=B.GOLD, gold=True),
    dict(name="青铜 / 纸白", hex="青铜 #4E6E62 · 纸白 #F6F1E7", role="文化内容 · 辅助图形与标签",
         field=B.PAPER, bg=B.PAPER, fg=B.BRONZE, gold=False),
    dict(name="纸白 / 朱砂", hex="纸白 #F6F1E7 · 朱砂 #B33A2B", role="节庆封套 · 反白与印章",
         field=B.CINNABAR, bg=B.CINNABAR, fg=B.PAPER, gold=False),
]


def marker(num, size=24, fg=B.CINNABAR, bg=B.PAPER_LIGHT):
    return (f'<span style="width:{size}px;height:{size}px;border-radius:50%;background:{fg};color:{bg};'
            f'display:inline-flex;align-items:center;justify-content:center;flex:none;'
            f'font-family:Montserrat,sans-serif;font-weight:700;font-size:{size * 0.5:.0f}px;line-height:1;">{num}</span>')


def anatomy_panel():
    s = 3.78
    cx, cy = 258.0, 234.0

    def pt(x, y):
        return cx + (x - 48) * s, cy + (y - 48) * s

    p1 = pt(20.85, 20.85)
    p2 = pt(48, 36.4)
    p3 = pt(48, 48)
    p4 = pt(30, 72.6)
    coin = (f'<g transform="translate({cx - 48 * s:.2f} {cy - 48 * s:.2f}) scale({s:.6f})">'
            f'{B.coin_inner("master", B.INK, B.PAPER_LIGHT)}</g>')
    marks = "".join(
        f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="11.5" fill="{B.CINNABAR}"/>'
        f'<text x="{x:.1f}" y="{y + 4.2:.1f}" text-anchor="middle" font-family="Montserrat,sans-serif" '
        f'font-weight="700" font-size="12.5" fill="{B.PAPER_LIGHT}">{n}</text></g>'
        for n, (x, y) in zip(("1", "2", "3", "4"), (p1, p2, p3, p4))
    )
    grid = f'<path d="M{cx} 36V432 M72 {cy}H444" stroke="#D8CCB6" stroke-width="1" stroke-dasharray="2 6" fill="none"/>'
    legend = "".join(
        f'<div style="display:flex;gap:12px;align-items:flex-start;">'
        f'{marker(n)}'
        f'<div>'
        f'<div style="display:flex;align-items:baseline;gap:8px;"><span style="font-weight:600;font-size:16.5px;">{name}</span>'
        f'<span class="mono" style="font-size:10px;color:{B.GRAY_LIGHT};letter-spacing:.14em;">{en}</span></div>'
        f'<div style="margin-top:3px;font-size:12.5px;line-height:1.5;color:{B.GRAY};">{desc}</div>'
        f'</div></div>'
        for n, name, en, desc in ANATOMY_ITEMS
    )
    return f'''
<div style="position:relative;width:760px;height:468px;background:{B.PAPER_LIGHT};border:1px solid {B.BORDER};overflow:hidden;">
  <svg width="470" height="468" viewBox="0 0 470 468" style="position:absolute;left:0;top:0;">
    {grid}
    {coin}
    {marks}
  </svg>
  <div style="position:absolute;left:462px;top:44px;width:272px;display:flex;flex-direction:column;gap:22px;">
    {legend}
  </div>
  <div style="position:absolute;left:488px;top:404px;width:244px;font-family:Montserrat,sans-serif;font-weight:600;font-size:10.5px;letter-spacing:.12em;color:{B.GRAY_LIGHT};">Ø86 · 96 × 96 BASE · VECTOR</div>
</div>'''


def color_card(c, i):
    if c["gold"]:
        coin = B.coin_svg("gold", B.GOLD, c["bg"], 132, uid=f"colGold{i}")
    else:
        coin = B.coin_svg("standard", c["fg"], c["bg"], 132)
    return f'''
<section style="border:1px solid {B.BORDER};background:{B.PAPER_LIGHT};display:flex;flex-direction:column;overflow:hidden;">
  <div style="height:196px;background:{c["field"]};display:flex;align-items:center;justify-content:center;border-bottom:1px solid {B.BORDER};">
    {coin}
  </div>
  <div style="padding:15px 18px 16px 18px;">
    <div style="font-weight:600;font-size:19px;line-height:1.2;letter-spacing:.02em;">{c["name"]}</div>
    <div style="margin-top:6px;font-size:11.5px;color:{B.GRAY};letter-spacing:.01em;">{c["hex"]}</div>
    <div style="margin-top:8px;font-size:12.5px;line-height:1.45;color:{B.GRAY};">{c["role"]}</div>
  </div>
</section>'''


def tile(bg, inner, border=None):
    b = f"border:1px solid {border};" if border else ""
    return (f'<div style="width:112px;height:112px;border-radius:28px;background:{bg};{b}'
            f'display:flex;align-items:center;justify-content:center;'
            f'box-shadow:0 10px 24px rgba(0,0,0,.32);flex:none;">{inner}</div>')


def arrow_svg():
    return (f'<div style="display:flex;align-items:center;justify-content:center;width:26px;height:158px;flex:none;">'
            f'<svg width="26" height="12" viewBox="0 0 26 12"><path d="M1 6H23M17 1.5L23 6L17 10.5" fill="none" '
            f'stroke="{B.GRAY_LIGHT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')


def stage(coin_html, title, spec):
    return f'''<div style="display:flex;flex-direction:column;align-items:center;flex:1;min-width:0;">
          <div style="height:158px;display:flex;align-items:center;justify-content:center;">{coin_html}</div>
          <div style="margin-top:10px;font-weight:600;font-size:15.5px;letter-spacing:.01em;">{title}</div>
          <div style="margin-top:4px;font-size:12px;color:{B.GRAY};white-space:nowrap;">{spec}</div>
        </div>'''


def build_10():
    colors = "".join(color_card(c, i) for i, c in enumerate(COLORWAYS))
    tiles = (
        tile(B.PAPER, B.coin_svg("standard", B.INK, B.PAPER, 70), border="rgba(0,0,0,.06)")
        + tile(B.INK_SOFT, B.coin_svg("gold", B.GOLD, B.INK_SOFT, 70, uid="tileGold"), border="rgba(255,255,255,.08)")
        + tile(B.CINNABAR, B.coin_svg("standard", B.PAPER, B.CINNABAR, 70), border="rgba(0,0,0,.08)")
        + tile(B.BRONZE, B.coin_svg("standard", B.PAPER, B.BRONZE, 70), border="rgba(0,0,0,.08)")
    )
    lock_app = B.lockup_svg(404, B.PAPER, B.INK, B.PAPER, mh=64.0, uid="appLock")
    scale_master = B.coin_svg("master", B.INK, B.PAPER_LIGHT, 132)
    scale_std = B.coin_svg("standard", B.INK, B.PAPER_LIGHT, 86)
    scale_simple = B.coin_svg("simple", B.INK, B.PAPER_LIGHT, 42)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-canvas-width="1600" data-canvas-height="1560" style="width:1600px;height:1560px;">
<head>
<meta charset="UTF-8">
<title>Datum 定盘 · 方孔盘 细节色彩与应用</title>
<style>
{B.HEAD_FONTS}
</style>
</head>
<body style="width:1600px;height:1560px;">
<main data-canvas-root style="width:1600px;height:1560px;position:relative;display:flex;flex-direction:column;background:{B.PAPER};">
<div style="position:relative;width:1600px;height:1528px;flex:none;">
  <header style="position:absolute;left:72px;top:46px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;">
    <span class="mono" style="font-size:15px;letter-spacing:.2em;">DATUM — LOGO SYSTEM</span>
    <span style="font-weight:500;font-size:16px;letter-spacing:.04em;color:{B.GRAY};">10 / 方孔盘 · 细节、色彩与应用</span>
  </header>
  <div style="position:absolute;left:72px;top:84px;width:1456px;display:flex;align-items:baseline;gap:16px;white-space:nowrap;">
    <span style="font-weight:600;font-size:22px;letter-spacing:.01em;">细节、色彩与应用</span>
    <span style="font-size:16px;color:{B.GRAY};">一枚钱的所有零件、五套配色，以及落到 App 图标与锁合里的样子。</span>
  </div>

  <div style="position:absolute;left:72px;top:140px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;">
    <div style="display:flex;align-items:baseline;gap:16px;">
      <span class="mono" style="font-size:12px;color:{B.CINNABAR};letter-spacing:.2em;">细节 / ANATOMY</span>
      <span class="serif" style="font-size:30px;letter-spacing:.02em;">一枚钱的四件零件</span>
    </div>
    <span style="font-size:14px;color:{B.GRAY};">96 × 96 基准画布，所有尺寸以 96 制定义</span>
  </div>
  <div style="position:absolute;left:72px;top:194px;width:760px;height:468px;">
    {anatomy_panel()}
  </div>
  <div style="position:absolute;left:864px;top:194px;width:664px;height:468px;display:flex;flex-direction:column;">
    <div class="mono" style="font-size:11.5px;color:{B.CINNABAR};letter-spacing:.2em;">规则 / SCALE</div>
    <div class="serif" style="margin-top:8px;font-size:28px;letter-spacing:.02em;">由繁到简，按尺寸换版</div>
    <p style="margin-top:10px;font-size:14.5px;line-height:1.75;color:{B.GRAY};">基准画布统一 96 × 96。大尺寸读出铭文与双郭，小尺寸逐级做减法——<br>同一枚钱，在 16 px 上也认得出来。</p>
    <div style="margin-top:14px;border:1px solid {B.BORDER};background:{B.PAPER_LIGHT};padding:14px 22px 16px 22px;display:flex;align-items:center;justify-content:space-between;">
      {stage(scale_master, "96 px 定盘钱", "≥ 72 px · 铭文 + 双郭")}
      {arrow_svg()}
      {stage(scale_std, "64 px 双郭", "32–72 px · 去铭文")}
      {arrow_svg()}
      {stage(scale_simple, "24 px 极简", "≤ 24 px · 只留方孔")}
    </div>
    <p style="margin-top:12px;font-size:13px;color:{B.GRAY};letter-spacing:.01em;">缩小只删不加：先删铭文，再删内外郭；圆盘与方孔永远保留。</p>
  </div>

  <div style="position:absolute;left:72px;top:696px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;">
    <div style="display:flex;align-items:baseline;gap:16px;">
      <span class="mono" style="font-size:12px;color:{B.CINNABAR};letter-spacing:.2em;">色彩 / FIVE COLORS</span>
      <span class="serif" style="font-size:30px;letter-spacing:.02em;">墨、纸、朱砂、鎏金、青铜</span>
    </div>
    <span style="font-size:14px;color:{B.GRAY};">五色各司其职：主标只用一色 + 纸白，不叠加渐变或描边</span>
  </div>
  <div style="position:absolute;left:72px;top:748px;width:1456px;height:336px;display:grid;grid-template-columns:repeat(5,1fr);gap:16px;">
    {colors}
  </div>

  <div style="position:absolute;left:0;top:1124px;width:1600px;height:356px;background:{B.INK};overflow:hidden;">
    <div style="position:absolute;left:72px;top:44px;width:360px;">
      <div class="mono" style="font-size:12px;color:{B.GOLD};letter-spacing:.22em;">应用 / APPLICATIONS</div>
      <div class="serif" style="margin-top:12px;font-size:36px;line-height:1.2;color:{B.PAPER};letter-spacing:.02em;">落到图标<br>与锁合里</div>
      <p style="margin-top:16px;font-size:14px;line-height:1.8;color:#CFC6B5;">四种底色的 App 图标，以及纸白反白的横向组合。图标统一用标准双郭，小尺寸自动切极简。</p>
    </div>
    <div style="position:absolute;left:512px;top:56px;width:1016px;display:flex;align-items:center;gap:38px;">
      <div>
        <div style="display:flex;align-items:center;gap:18px;">{tiles}</div>
        <div style="margin-top:18px;display:flex;justify-content:space-between;align-items:baseline;">
          <span class="mono" style="font-size:10.5px;color:{B.GOLD};letter-spacing:.16em;">APP ICON · 4 GROUNDS</span>
          <span style="font-size:12px;color:#9C9383;">112 px 示意 · 输出 1024 px 母版</span>
        </div>
      </div>
      <span style="width:1px;height:196px;background:rgba(246,241,231,.16);display:block;flex:none;"></span>
      <div>
        {lock_app}
        <div style="margin-top:18px;display:flex;justify-content:space-between;align-items:baseline;">
          <span class="mono" style="font-size:10.5px;color:{B.GOLD};letter-spacing:.16em;">HORIZONTAL LOCKUP</span>
          <span style="font-size:12px;color:#9C9383;">纸白反白 · 深底专用</span>
        </div>
      </div>
    </div>
  </div>

  <footer style="position:absolute;left:72px;top:1496px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;font-size:13px;color:{B.GRAY};letter-spacing:.01em;">
    <span>方孔盘 · 深化 10　｜　颜色、细节与资产规格以本板为准。</span>
    <span>确认后输出 SVG / PNG 全套资产与 01–05 规范板。</span>
  </footer>
</div>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</main>
</body>
</html>
"""
    out = OUT / "10-方孔盘-细节色彩与应用.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html))


if __name__ == "__main__":
    build_10()