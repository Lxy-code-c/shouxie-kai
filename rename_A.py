# -*- coding: utf-8 -*-
"""改名为「手写楷」并做一轮体检修复：名称表、度量、空字形、极值、重复 cmap。"""
import os, sys
from fontTools.ttLib import TTFont

SRC = sys.argv[1]
DST = sys.argv[2]

FAM = "Shouxie Kai"
FAMCN = "手写楷"
PS = "ShouxieKai-Regular"
VER = "3.500"

f = TTFont(SRC)
name = f["name"]
for rec in list(name.names):
    if rec.nameID in (8, 9, 11, 12):
        name.names.remove(rec)

def s(nid, val, plat=3, enc=1, lang=0x409):
    name.setName(val, nid, plat, enc, lang)

s(1, FAM); s(2, "Regular"); s(3, f"{VER};SHOUXIE;{PS}")
s(4, f"{FAM} Regular"); s(5, f"Version {VER}"); s(6, PS)
s(16, FAM); s(17, "Regular")
s(1, FAMCN, 3, 1, 0x0804)
s(2, "常规", 3, 1, 0x0804)
s(4, FAMCN, 3, 1, 0x0804)
s(16, FAMCN + " Regular", 3, 1, 0x0804)
s(17, "常规", 3, 1, 0x0804)
s(0, "手写楷 Shouxie Kai 基于 MaokenYingBiKaiShuJ (SIL OFL 1.1) "
       "与 LXGW WenKai (SIL OFL 1.1) 改造；端正扶正、轮廓磨圆、加粗、符号重绘。"
       "Derived font, SIL Open Font License 1.1.")
s(7, "猫啃网 Maoken / 随峰体 阿坤 / LXGW WenKai 落霞孤鹜", 3, 1, 0x409)
s(7, "猫啃网 Maoken / 随峰体 阿坤 / 霞鹜文楷 落霞孤鹜", 3, 1, 0x0804)

for t in ("vmtx", "vhea"):
    if t in f:
        del f[t]
f["head"].fontRevision = 3.5
f["OS/2"].achVendID = "    "
glyf, hmtx = f["glyf"], f["hmtx"]
order = f.getGlyphOrder()
cmap = f["cmap"].getBestCmap()

stats = {"lsb_fix": 0, "empty": [], "wide": [], "adv0": []}
for gn in order:
    g = glyf[gn]
    nc = getattr(g, "numberOfContours", 0)
    if nc != 0 and not g.isComposite():
        try:
            g.recalcBounds(glyf)
        except Exception:
            pass
        adv, lsb = hmtx.metrics[gn]
        want = getattr(g, "xMin", 0)
        if lsb != want:
            hmtx.metrics[gn] = (adv, want)
            stats["lsb_fix"] += 1
        if g.xMax > 1100 or g.xMin < -300:
            stats["wide"].append((gn, g.xMin, g.xMax))

mapped = {}
for code, gn in cmap.items():
    mapped.setdefault(gn, []).append(code)
for gn, codes in mapped.items():
    g = glyf[gn]
    if getattr(g, "numberOfContours", 0) == 0:
        stats["empty"].append((codes[0], gn))
for code, gn in cmap.items():
    if hmtx.metrics[gn][0] <= 0:
        stats["adv0"].append((code, gn))

# 统一 cmap 子表内容：format4 只留 BMP，format12 全量，去掉重复的 format6
keep = []
for t in f["cmap"].tables:
    if t.platformID == 1:
        continue
    keep.append(t)
f["cmap"].tables = keep
best = f["cmap"].getBestCmap()
for t in f["cmap"].tables:
    if t.format == 4:
        t.cmap = {c: g for c, g in best.items() if c <= 0xFFFF}
    elif t.format == 12:
        t.cmap = dict(best)

# 度量极值
os2 = f["OS/2"]
allg = [glyf[n] for n in order if getattr(glyf[n], "numberOfContours", 0) != 0]
if allg:
    os2.sTypoAscender = os2.sTypoAscender or 880
    os2.usWinAscent = max(1040, max(g.yMax for g in allg))
    os2.usWinDescent = max(320, -min(g.yMin for g in allg))
    os2.usMaxContext = 2

# 重算 xAvgCharWidth
adv = [hmtx.metrics[cmap[ord(c)]][0] for c in
       "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 "
       if ord(c) in cmap]
if adv:
    os2.xAvgCharWidth = round(sum(adv) / len(adv))

# maxp
npts = ncon = ncomp = 0
for g in glyf.glyphs.values():
    nc = getattr(g, "numberOfContours", 0)
    if nc > 0 and not g.isComposite():
        npts = max(npts, len(g.coordinates)); ncon = max(ncon, nc)
    elif getattr(g, "isComposite", None) and hasattr(g, "numberOfContours") and g.numberOfContours == -1:
        ncomp = max(ncomp, len(g.components))
f["maxp"].maxPoints = npts
f["maxp"].maxContours = ncon
f["maxp"].maxComponentElements = max(f["maxp"].maxComponentElements, ncomp)
f["maxp"].numGlyphs = len(order)

f.save(DST)
print("saved", DST)
print("lsb 修正", stats["lsb_fix"], "| 空字形映射", len(stats["empty"]),
      "| 超宽字形", len(stats["wide"]), "| 零步进", len(stats["adv0"]))
print("空字形样例", stats["empty"][:8])
print("超宽样例", stats["wide"][:8])
