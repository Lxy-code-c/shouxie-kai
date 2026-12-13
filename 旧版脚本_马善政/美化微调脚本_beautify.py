# -*- coding: utf-8 -*-
"""
美化微调（安全仿射层）：轻微宽高优化 + 重心上提，保持端正。
注意：笔画加粗、笔锋重绘不属于仿射变换范畴，脚本不做无损笔画级修改。
"""
import os
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "output", "状元笔记楷_7079备份.ttf")
DST = os.path.join(BASE, "output", "状元笔记楷.ttf")

SX = 1.012    # 横向略宽
SY = 1.005    # 纵向略高
LIFT = 6      # 重心上提（千分比 em）

f = TTFont(SRC)
glyf = f["glyf"]

for gn in glyf.keys():
    g = glyf[gn]
    if g.isComposite():
        continue
    if g.numberOfContours <= 0:
        continue
    coords = g.coordinates
    for i, (x, y) in enumerate(coords):
        coords[i] = (round(x * SX), round(y * SY + LIFT))

for gn in glyf.keys():
    g = glyf[gn]
    if g.numberOfContours > 0 and not g.isComposite():
        g.recalcBounds(glyf)
    for attr in ("xMin", "xMax", "yMin", "yMax"):
        v = getattr(g, attr, None)
        if isinstance(v, float):
            setattr(g, attr, int(round(v)))

hmtx = f["hmtx"]
for gn, (adv, lsb) in hmtx.metrics.items():
    hmtx.metrics[gn] = (round(adv * SX), round(lsb * SX))

f.save(DST)
chk = TTFont(DST)
print("[完成] 美化候选版导出，字符数:", len(chk["cmap"].getBestCmap()))
