# -*- coding: utf-8 -*-
"""字库完善：补间隔号、重算平均字宽与 maxp 极值。"""
import copy, os
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "output", "状元笔记楷.ttf")
DST = SRC

f = TTFont(SRC)
glyf = f["glyf"]
cmap = f["cmap"].getBestCmap()

# 1) 补 U+00B7 间隔号（复制句号轮廓，缩为居中圆点）
if 0x00B7 not in cmap:
    period = glyf["period"]
    dot = copy.deepcopy(period)
    # 原轮廓中心 (86.5,123)，直径约 113x158；缩到直径 96，移到字面中心 (500,520)
    cx, cy = 86.5, 123.0
    sx, sy = 0.85, 0.6
    coords = dot.coordinates
    for i, (x, y) in enumerate(coords):
        nx = 500 + (x - cx) * sx
        ny = 520 + (y - cy) * sy
        coords[i] = (round(nx), round(ny))
    dot.recalcBounds(glyf)
    dot.name = "periodcentered"
    glyf["periodcentered"] = dot
    # cmap 挂接（所有子表）
    for t in f["cmap"].tables:
        t.cmap[0x00B7] = "periodcentered"
    hmtx = f["hmtx"]
    hmtx.metrics["periodcentered"] = (500, 200)
    print("[补字] U+00B7 间隔号")

# 2) 重算 xAvgCharWidth（拉丁字母 + 数字 + 空格 的平均字宽）
avg_chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "
adv = []
for ch in avg_chars:
    gname = cmap.get(ord(ch))
    if gname and gname in f["hmtx"].metrics:
        adv.append(f["hmtx"].metrics[gname][0])
if adv:
    f["OS/2"].xAvgCharWidth = round(sum(adv) / len(adv))
    print("[度量] xAvgCharWidth =", f["OS/2"].xAvgCharWidth)

# 3) 重算 maxp 极值
max_points = max_contours = 0
max_cpts = max_ccontours = 0
for gn in f.getGlyphOrder():
    g = glyf[gn]
    if g.isComposite():
        pts = sum(len(glyf[c.glyphName].coordinates) for c in g.components if c.glyphName in glyf)
        max_cpts = max(max_cpts, pts)
        max_ccontours = max(max_ccontours, len(g.components))
    elif g.numberOfContours > 0:
        max_points = max(max_points, len(g.coordinates))
        max_contours = max(max_contours, g.numberOfContours)
mp = f["maxp"]
mp.maxPoints = max_points
mp.maxContours = max_contours
mp.maxCompositePoints = max_cpts
mp.maxCompositeContours = max_ccontours
print("[maxp] maxPoints", max_points, "maxContours", max_contours,
      "maxCompositePoints", max_cpts, "maxCompositeContours", max_ccontours)

f.save(DST)

# 校验
chk = TTFont(DST)
print("[校验] 字符数", len(chk["cmap"].getBestCmap()),
      "| 00B7:", 0x00B7 in chk["cmap"].getBestCmap())
