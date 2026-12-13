# -*- utf-8 -*-
"""把加粗后的文楷基体整理为正式成品：改族名/PS名、补版权、清厂商、重算度量。"""
import os
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "output", "test_wk_p7.ttf")
DST = os.path.join(BASE, "output", "状元笔记楷_文楷加粗.ttf")

FAM, FAMCN, PS = "Zhuangyuan Note Kai", "状元笔记楷", "ZhuangyuanNoteKai-Regular"
VER = "2.000"

f = TTFont(SRC)
name = f["name"]
for rec in list(name.names):
    if rec.nameID in (8, 9, 11, 12):
        name.names.remove(rec)

def s(nid, val, lang=0x409):
    name.setName(val, nid, 3, 1, lang)

s(1, FAM); s(2, "Regular"); s(4, f"{FAM} Regular"); s(6, PS)
s(16, FAM); s(17, "Regular")
s(3, f"{VER};ZHUANGYUAN;{PS}"); s(5, f"Version {VER}")
name.setName(FAMCN, 1, 3, 1, 0x0804)
name.setName(
    "Copyright 2024-2026 LXGW (https://github.com/lxgw/LxgwWenKaiGB-Lite); "
    "Copyright 2020 The Klee Project Authors. Modified (emboldened) and derived "
    "as '状元笔记楷' under SIL OFL 1.1.", 0, 3, 1, 0x409)

f["head"].fontRevision = float(VER)
f["OS/2"].achVendID = "    "

cmap = f["cmap"].getBestCmap()
hmtx = f["hmtx"]
adv = [hmtx.metrics[cmap[ord(c)]][0] for c in
       "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "
       if ord(c) in cmap and cmap[ord(c)] in hmtx.metrics]
if adv:
    f["OS/2"].xAvgCharWidth = round(sum(adv) / len(adv))

glyf = f["glyf"]
mp_, mc_ = 0, 0
for gn in f.getGlyphOrder():
    g = glyf[gn]
    if g.numberOfContours > 0 and not g.isComposite():
        mp_ = max(mp_, len(g.coordinates))
        mc_ = max(mc_, g.numberOfContours)
f["maxp"].maxPoints = mp_
f["maxp"].maxContours = mc_

f.save(DST)
c = TTFont(DST)
print("ok", DST, len(c["cmap"].getBestCmap()), c["name"].getDebugName(1))
