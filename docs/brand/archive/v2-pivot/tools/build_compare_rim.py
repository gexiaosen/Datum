#!/usr/bin/env python3
"""生成「双郭 vs 重轮」对照说明图（1500×1000），朱砂底白铜钱。"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_coin_deepdive as B  # noqa: E402

OUT = HERE.parent / "boards" / "preview" / "_wip_compare_rim.html"

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><title>双郭 vs 重轮</title>
<style>
{B.HEAD_FONTS}
body{{background:{B.CINNABAR};color:{B.PAPER};}}
</style></head>
<body style="width:1500px;height:1000px;">
<main style="position:relative;width:1500px;height:1000px;background:{B.CINNABAR};overflow:hidden;">
  <header style="position:absolute;left:64px;top:40px;width:1372px;display:flex;justify-content:space-between;align-items:baseline;">
    <span class="mono" style="font-size:13.5px;letter-spacing:.2em;">DATUM — 方孔盘</span>
    <span style="font-size:14.5px;letter-spacing:.06em;color:rgba(246,241,231,.78);">标准图形标 / 二选一</span>
  </header>
  <div class="serif" style="position:absolute;left:64px;top:84px;font-size:46px;line-height:1.2;letter-spacing:.02em;">「双郭」和「重轮」，差在一条白线。</div>
  <div style="position:absolute;left:66px;top:152px;font-size:16.5px;color:rgba(246,241,231,.82);letter-spacing:.02em;">一个是整盘双线，一个是外环 + 内盘；先看结构，再看适合的场景。</div>
  <div style="position:absolute;left:64px;top:200px;width:1372px;height:1px;background:rgba(246,241,231,.26);"></div>

  <div style="position:absolute;left:64px;top:228px;width:656px;">
    <div style="display:flex;align-items:baseline;gap:14px;">
      <span class="mono" style="font-size:13px;color:rgba(246,241,231,.75);">01</span>
      <span class="serif" style="font-size:40px;line-height:1;letter-spacing:.03em;">双郭</span>
      <span class="mono" style="font-size:12px;letter-spacing:.18em;color:rgba(246,241,231,.75);">DOUBLE RIM</span>
      <span style="margin-left:auto;font-size:13.5px;color:rgba(246,241,231,.72);">整盘双线 · 最像一枚真的古钱</span>
    </div>
    <div style="margin-top:22px;height:292px;display:flex;align-items:center;justify-content:center;">
      {B.coin_svg("standard", B.PAPER, B.CINNABAR, 286)}
    </div>
    <div style="margin-top:18px;display:flex;flex-direction:column;gap:7px;font-size:15.5px;line-height:1.4;">
      <div><b style="font-weight:600;">外郭</b>　最外一圈细白线，收住整枚圆盘</div>
      <div><b style="font-weight:600;">内郭</b>　方孔外再套一圈方框，层次最完整</div>
      <div><b style="font-weight:600;">方孔</b>　22 × 22，居中压住盘心</div>
    </div>
    <div style="margin-top:19px;display:flex;align-items:center;gap:20px;">
      <div style="display:flex;align-items:flex-end;gap:14px;">
        {B.coin_svg("standard", B.PAPER, B.CINNABAR, 46)}
        {B.coin_svg("standard", B.PAPER, B.CINNABAR, 26)}
      </div>
      <span style="font-size:13px;color:rgba(246,241,231,.78);">40 / 24 px：双线都还立得住，小尺寸稳定</span>
    </div>
    <div style="margin-top:16px;font-size:14px;color:rgba(246,241,231,.85);letter-spacing:.02em;">
      <span style="color:{B.PAPER};font-weight:600;">适合</span>　标准图形标 · 横向锁合 · 常规 App 图标 · 界面小尺寸
    </div>
  </div>

  <div style="position:absolute;left:750px;top:232px;width:1px;height:630px;background:rgba(246,241,231,.22);"></div>

  <div style="position:absolute;left:782px;top:228px;width:654px;">
    <div style="display:flex;align-items:baseline;gap:14px;">
      <span class="mono" style="font-size:13px;color:rgba(246,241,231,.75);">02</span>
      <span class="serif" style="font-size:40px;line-height:1;letter-spacing:.03em;">重轮</span>
      <span class="mono" style="font-size:12px;letter-spacing:.18em;color:rgba(246,241,231,.75);">DOUBLE RING</span>
      <span style="margin-left:auto;font-size:13.5px;color:rgba(246,241,231,.72);">外环 + 内盘，中间留一道空</span>
    </div>
    <div style="margin-top:22px;height:292px;display:flex;align-items:center;justify-content:center;">
      {B.coin_svg("double", B.PAPER, B.CINNABAR, 286)}
    </div>
    <div style="margin-top:18px;display:flex;flex-direction:column;gap:7px;font-size:15.5px;line-height:1.4;">
      <div><b style="font-weight:600;">外环</b>　一圈独立的细圆环，与盘面分开</div>
      <div><b style="font-weight:600;">内盘</b>　实心小盘 Ø62，中间只留方孔</div>
      <div><b style="font-weight:600;">轮间</b>　外环与内盘之间留出一圈朱砂空</div>
    </div>
    <div style="margin-top:19px;display:flex;align-items:center;gap:20px;">
      <div style="display:flex;align-items:flex-end;gap:14px;">
        {B.coin_svg("double", B.PAPER, B.CINNABAR, 46)}
        {B.coin_svg("double", B.PAPER, B.CINNABAR, 26)}
      </div>
      <span style="font-size:13px;color:rgba(246,241,231,.78);">40 / 24 px：外环和盘开始粘在一起，小尺寸易糊</span>
    </div>
    <div style="margin-top:16px;font-size:14px;color:rgba(246,241,231,.85);letter-spacing:.02em;">
      <span style="color:{B.PAPER};font-weight:600;">适合</span>　徽章 · 深色底 · 封套与实体物料 · 需要更轻更透的场合
    </div>
  </div>

  <div style="position:absolute;left:64px;top:896px;width:1372px;height:1px;background:rgba(246,241,231,.26);"></div>
  <footer style="position:absolute;left:64px;top:916px;width:1372px;display:flex;justify-content:space-between;align-items:baseline;">
    <span style="font-size:14px;color:rgba(246,241,231,.9);">主色已记下：朱砂底 <span class="mono" style="font-size:12.5px;">#B33A2B</span> + 纸白铜钱 <span class="mono" style="font-size:12.5px;">#F6F1E7</span></span>
    <span style="font-size:14px;color:rgba(246,241,231,.82);">回复 01 / 02 选定标准标，我按朱砂主色出全套资产。</span>
  </footer>
</main>
</body></html>"""
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html))
