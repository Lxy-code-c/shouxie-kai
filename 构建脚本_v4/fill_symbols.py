# -*- coding: utf-8 -*-
"""文楷缺 ✔(2714) ✘(2718)：直接复用同族已有 ✓(2713) ✗(2717) 轮廓，仅补 cmap 映射，不新增字形。"""
import sys
from fontTools.ttLib import TTFont

NEW = sys.argv[1]
# 缺码位 -> 已有轮廓码位
MAP = {0x2714: 0x2713, 0x2718: 0x2717}

f = TTFont(NEW)
for t in f["cmap"].tables:
    for cp, src in MAP.items():
        if src in t.cmap:
            t.cmap[cp] = t.cmap[src]

f.save(NEW)
print("remapped", {hex(k): hex(v) for k, v in MAP.items()})
