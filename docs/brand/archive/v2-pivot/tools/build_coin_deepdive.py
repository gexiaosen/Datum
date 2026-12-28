#!/usr/bin/env python3
"""生成 Datum · 定盘「方孔盘」深化提案（09 主章与外形 / 10 细节色彩与应用）。

选定 C 方孔盘之后的深化：
  - 定盘钱：内外双郭 + 上「定」下「盘」铭文（大尺寸主章）
  - 双郭：去掉铭文的标准图形标（32–96 px 通用）
  - 重轮 / 方盘：两种外形家族
  - 五色：玄墨 / 纸白 / 朱砂 / 鎏金 / 青铜

输出：
  docs/brand/boards/09-方孔盘-主章与外形.html  (1600×1280)
  docs/brand/boards/10-方孔盘-细节色彩与应用.html (1600×1560)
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

INK = "#161616"
INK_SOFT = "#262626"
PAPER = "#F6F1E7"
PAPER_LIGHT = "#FBF8F1"
PAPER_STAGE = "#F2EBDD"
BORDER = "#E1D7C5"
GRAY = "#6F685C"
GRAY_LIGHT = "#A79E8D"
CINNABAR = "#B33A2B"
GOLD = "#A9814A"
GOLD_HI = "#D2AF74"
GOLD_LO = "#8C6838"
BRONZE = "#4E6E62"

FS = 100.0
EN_TRACK = L.EN_TRACK
ZH_SIZE = L.ZH_SIZE
ZH_TRACK = L.ZH_TRACK
GAP1 = L.GAP1_INK
GAP2 = L.GAP2_INK

_en_d, _en_box, _en_w = L.text_block(L.FONT_EN, "Datum", FS, EN_TRACK)
_zh_d, _zh_box, _zh_w = L.text_block(L.FONT_ZH, "定盘", ZH_SIZE, ZH_TRACK)
CAP_C = _en_box[1] / 2

_GLYPH = {}
for _ch in ("定", "盘"):
    _GLYPH[_ch] = L.text_block(L.FONT_ZH, _ch, FS, 0)


def glyph_in_box(ch, size, cx, cy, fill):
    d, box, _ = _GLYPH[ch]
    minx, miny, maxx, maxy = box
    s = size / (maxy - miny)
    tx = cx - (minx + maxx) / 2 * s
    ty = cy - (miny + maxy) / 2 * s
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})"><path fill="{fill}" d="{d}"/></g>'


def gold_defs(uid):
    return (f'<defs><radialGradient id="{uid}" cx="36%" cy="30%" r="82%">'
            f'<stop offset="0" stop-color="{GOLD_HI}"/><stop offset="0.52" stop-color="{GOLD}"/>'
            f'<stop offset="1" stop-color="{GOLD_LO}"/></radialGradient></defs>')


def _fill(kind, fg, bg, uid):
    """主体（盘面）填充：gold 用渐变，其余用纯色。"""
    if kind == "gold":
        return gold_defs(uid), f"url(#{uid})"
    return "", fg


def coin_inner(kind, fg, bg, uid="g0"):
    """96×96 方孔盘图形；kind ∈ master / standard / simple / double / square / gold / gold_master。"""
    body_kind = {"gold": "standard", "gold_master": "master"}.get(kind, kind)
    defs, fill = _fill("gold" if kind in ("gold", "gold_master") else kind, fg, bg, uid)
    if body_kind == "master":
        return (defs + f'<circle cx="48" cy="48" r="43" fill="{fill}"/>'
                f'<circle cx="48" cy="48" r="38.4" fill="none" stroke="{bg}" stroke-width="1.8"/>'
                f'<rect x="36.4" y="36.4" width="23.2" height="23.2" rx="2" fill="none" stroke="{bg}" stroke-width="1.8"/>'
                f'<rect x="41" y="41" width="14" height="14" rx="1.2" fill="{bg}"/>'
                + glyph_in_box("定", 16.5, 48, 23.4, bg)
                + glyph_in_box("盘", 16.5, 48, 72.6, bg))
    if body_kind == "standard":
        return (defs + f'<circle cx="48" cy="48" r="43" fill="{fill}"/>'
                f'<circle cx="48" cy="48" r="37.2" fill="none" stroke="{bg}" stroke-width="2"/>'
                f'<rect x="37" y="37" width="22" height="22" rx="1.6" fill="{bg}"/>'
                f'<rect x="31.8" y="31.8" width="32.4" height="32.4" rx="2.4" fill="none" stroke="{bg}" stroke-width="2.2"/>')
    if body_kind == "simple":
        return (defs + f'<circle cx="48" cy="48" r="43" fill="{fill}"/>'
                f'<rect x="35" y="35" width="26" height="26" rx="2" fill="{bg}"/>')
    if body_kind == "double":
        return (defs + f'<circle cx="48" cy="48" r="40" fill="none" stroke="{fill}" stroke-width="5"/>'
                f'<circle cx="48" cy="48" r="31" fill="{fill}"/>'
                f'<rect x="38" y="38" width="20" height="20" rx="1.6" fill="{bg}"/>')
    if body_kind == "square":
        return (defs + f'<rect x="7" y="7" width="82" height="82" rx="17" fill="{fill}"/>'
                f'<rect x="35" y="35" width="26" height="26" rx="2" fill="{bg}"/>')
    raise ValueError(kind)


def coin_svg(kind, fg, bg, size, uid="g0"):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 96 96" '
            f'aria-label="Datum 定盘 方孔盘">{coin_inner(kind, fg, bg, uid)}</svg>')


def lockup_svg(width, mark_fg, mark_bg, text_fg, mark_kind="standard", mh=64.0, uid="l0"):
    """横向组合：方孔盘 + Datum + 定盘（viewBox 取实际墨迹外框）。"""
    inner = coin_inner(("gold_master" if mark_kind == "master" else "gold") if mark_fg == "gold" else mark_kind,
                       (GOLD if mark_fg == "gold" else mark_fg), mark_bg, uid)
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
            f'<g fill="{text_fg}">{"".join(parts)}</g></svg>')


HEAD_FONTS = f"""
@font-face{{font-family:'Montserrat';src:url('{FONT_M500}') format('truetype');font-weight:500;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M600}') format('truetype');font-weight:600;font-style:normal;}}
@font-face{{font-family:'Montserrat';src:url('{FONT_M700}') format('truetype');font-weight:700;font-style:normal;}}
@font-face{{font-family:'Source Han Sans SC VF';src:url('{FONT_SHS}') format('opentype');font-weight:250 900;font-style:normal;}}
@font-face{{font-family:'Source Han Serif CN';src:url('{FONT_SERIF}') format('opentype');font-weight:600;font-style:normal;}}
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{background:{PAPER};}}
body{{font-family:'Source Han Sans SC VF','PingFang SC',sans-serif;color:{INK};-webkit-font-smoothing:antialiased;font-weight:400;}}
svg{{display:block;}}
.serif{{font-family:'Source Han Serif CN','Songti SC',serif;font-weight:600;}}
.mono{{font-family:'Montserrat',sans-serif;font-weight:600;letter-spacing:.16em;}}
"""


# ═══════════════════════════════════════════════════════════════════════════
# Board 09 — 主章与外形
# ═══════════════════════════════════════════════════════════════════════════
SHAPES = [
    dict(no="01", name="定盘钱", en="MASTER EMBLEM", kind="master",
         desc="内外双郭，上「定」下「盘」，铭文嵌进钱面。<br>只用于大尺寸主视觉、封套与品牌章。",
         note="96 基准 · Ø86 · 外郭 1.8 / 内郭 1.8 · 铭文 16.5"),
    dict(no="02", name="双郭", en="DOUBLE RIM", kind="standard",
         desc="去掉铭文的标准图形标，只留内外双郭与方孔。<br>32–96 px 通用，锁合、界面、图标皆可。",
         note="96 基准 · Ø86 · 外环 2 · 内框 2.2 · 方孔 22"),
    dict(no="03", name="重轮", en="DOUBLE RING", kind="double",
         desc="外环与内盘分开，双轮夹一道留白。<br>更厚重，适合徽章、深色底与实体物料。",
         note="96 基准 · 外环 Ø85 / 环宽 5 · 内盘 Ø62 · 孔 20"),
    dict(no="04", name="方盘", en="SQUARE DISC", kind="square",
         desc="圆角方盘配方孔，轮廓更稳更现代。<br>给 App 图标、头像与方版物料多一个选择。",
         note="96 基准 · 方盘 82 · 圆角 17 · 方孔 26"),
]


def shape_card(c):
    return f'''
<section style="border:1px solid {BORDER};background:{PAPER_LIGHT};padding:22px 22px 20px 22px;display:flex;flex-direction:column;overflow:hidden;">
  <div style="display:flex;align-items:baseline;gap:10px;white-space:nowrap;">
    <span class="mono" style="font-size:12.5px;color:{GRAY_LIGHT};">{c["no"]}</span>
    <span style="font-weight:600;font-size:23px;line-height:1;letter-spacing:.02em;">{c["name"]}</span>
    <span class="mono" style="font-size:11px;color:{GRAY};">{c["en"]}</span>
  </div>
  <p style="margin-top:9px;font-size:14px;line-height:1.55;color:{GRAY};">{c["desc"]}</p>
  <div style="margin-top:14px;height:224px;background:{PAPER_STAGE};border:1px solid #EAE1D1;display:flex;align-items:center;justify-content:center;">
    {coin_svg(c["kind"], INK, PAPER_STAGE, 188)}
  </div>
  <p style="margin-top:13px;font-size:12px;line-height:1.5;color:{GRAY_LIGHT};letter-spacing:.01em;">{c["note"]}</p>
</section>'''


def build_09():
    cards = "".join(shape_card(c) for c in SHAPES)
    lock_hero = lockup_svg(430, "gold", INK, PAPER, mh=64.0, uid="heroGold")
    mini_gold = coin_svg("gold_master", GOLD, INK, 330, uid="heroCoin")
    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-canvas-width="1600" data-canvas-height="1280" style="width:1600px;height:1280px;">
<head>
<meta charset="UTF-8">
<title>Datum 定盘 · 方孔盘 主章与外形</title>
<style>
{HEAD_FONTS}
</style>
</head>
<body style="width:1600px;height:1280px;">
<main data-canvas-root style="width:1600px;height:1280px;position:relative;display:flex;flex-direction:column;background:{PAPER};">
<div style="position:relative;width:1600px;height:1248px;flex:none;">
  <header style="position:absolute;left:72px;top:46px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;">
    <span class="mono" style="font-size:15px;letter-spacing:.2em;">DATUM — LOGO SYSTEM</span>
    <span style="font-weight:500;font-size:16px;letter-spacing:.04em;color:{GRAY};">09 / 方孔盘 · 主章与外形</span>
  </header>
  <div style="position:absolute;left:72px;top:84px;width:1456px;display:flex;align-items:baseline;gap:16px;white-space:nowrap;">
    <span style="font-weight:600;font-size:22px;letter-spacing:.01em;">方孔盘 · 主章与外形</span>
    <span style="font-size:16px;color:{GRAY};">选定方孔盘之后：以一枚「定盘钱」为核心，立双郭、补铭文，再给出四种外形家族。</span>
  </div>

  <div style="position:absolute;left:0;top:140px;width:1600px;height:500px;background:{INK};overflow:hidden;">
    <div style="position:absolute;left:120px;top:-110px;width:640px;height:640px;background:radial-gradient(circle, rgba(169,129,74,.18) 0%, rgba(169,129,74,0) 68%);"></div>
    <div style="position:absolute;left:146px;top:80px;width:340px;height:340px;border-radius:50%;border:1px solid rgba(169,129,74,.28);"></div>
    <div style="position:absolute;left:166px;top:100px;width:300px;height:300px;display:flex;align-items:center;justify-content:center;">
      {mini_gold}
    </div>
    <div style="position:absolute;left:166px;top:426px;width:300px;text-align:center;">
      <div class="mono" style="font-size:11.5px;color:{GOLD};letter-spacing:.2em;">THE DATUM COIN · MASTER EMBLEM</div>
    </div>
    <div style="position:absolute;left:620px;top:58px;width:880px;">
      <div style="display:flex;align-items:center;gap:12px;">
        <span class="mono" style="font-size:12px;color:{GOLD};letter-spacing:.22em;">核心主章 / MASTER EMBLEM</span>
        <span style="width:56px;height:1px;background:{GOLD};opacity:.7;"></span>
      </div>
      <div class="serif" style="margin-top:22px;font-size:58px;line-height:1.18;color:{PAPER};letter-spacing:.02em;">外圆内方，一孔定盘。</div>
      <p style="margin-top:20px;font-size:17px;line-height:1.85;color:#CFC6B5;max-width:800px;">圆是盘，方孔是基准；外郭收边，内郭定孔，上「定」下「盘」。<br>从一枚古钱里取形，把 Datum 的基准点做成看得见、记得住的品牌主章。</p>
      <div style="margin-top:30px;display:flex;align-items:center;gap:42px;">
        <div style="display:flex;align-items:center;">{lock_hero}</div>
        <div style="display:flex;align-items:center;gap:9px;padding-left:4px;">
          <span style="width:10px;height:10px;background:{INK};border:1px solid rgba(246,241,231,.32);display:block;"></span>
          <span style="width:10px;height:10px;background:{PAPER};display:block;"></span>
          <span style="width:10px;height:10px;background:{CINNABAR};display:block;"></span>
          <span style="width:10px;height:10px;background:{GOLD};display:block;"></span>
          <span style="width:10px;height:10px;background:{BRONZE};display:block;"></span>
          <span style="margin-left:4px;font-size:12.5px;color:#9C9383;letter-spacing:.05em;">玄墨 · 纸白 · 朱砂 · 鎏金 · 青铜</span>
        </div>
      </div>
    </div>
  </div>

  <div style="position:absolute;left:72px;top:674px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;">
    <div style="display:flex;align-items:baseline;gap:16px;">
      <span class="mono" style="font-size:12px;color:{CINNABAR};letter-spacing:.2em;">外形 / FOUR FORMS</span>
      <span class="serif" style="font-size:30px;letter-spacing:.02em;">四种外形，一副骨架</span>
    </div>
    <span style="font-size:14px;color:{GRAY};">同一枚方孔盘，按尺寸与场景分工</span>
  </div>
  <div style="position:absolute;left:72px;top:728px;width:1456px;height:474px;display:grid;grid-template-columns:repeat(4,1fr);gap:20px;">
    {cards}
  </div>
  <footer style="position:absolute;left:72px;top:1216px;width:1456px;display:flex;justify-content:space-between;align-items:baseline;font-size:13px;color:{GRAY};letter-spacing:.01em;">
    <span>方孔盘 · 深化 09　｜　全部为纯矢量，颜色仅用墨、纸、朱砂、鎏金、青铜五色。</span>
    <span>细节、配色与应用见 10 号板。</span>
  </footer>
</div>
<div data-canvas-bottom-safe-area="32" style="width:1600px;height:32px;flex:none;"></div>
</main>
</body>
</html>
"""
    out = OUT / "09-方孔盘-主章与外形.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html))


if __name__ == "__main__":
    build_09()
