# -*- coding: utf-8 -*-
"""A 版正式化：从文楷加粗供体补齐猫啃缺失码位、替换 ⑳ Logo、统一符号区；不动名称表（rename_fix 负责）。"""
import copy, os, sys
from fontTools.ttLib import TTFont

SRC = sys.argv[1]
DONOR = sys.argv[2]
DST = sys.argv[3]

RANGES = [(0x00A0, 0x00BF), (0x2000, 0x206F), (0x2070, 0x209F),
          (0x20A0, 0x20BF), (0x2100, 0x214F), (0x2150, 0x218F),
          (0x2190, 0x21FF), (0x2200, 0x22FF), (0x2300, 0x23FF),
          (0x2460, 0x24FF), (0x25A0, 0x25FF), (0x2600, 0x26FF),
          (0x2700, 0x27BF), (0x3000, 0x303F), (0xFE10, 0xFE1F),
          (0xFE30, 0xFE4F), (0xFF01, 0xFF0F), (0xFF1A, 0xFF20),
          (0xFF3B, 0xFF40), (0xFF5B, 0xFF65)]
KEEP = set("!\"'(),.:;?@[]`{}")

f = TTFont(SRC)
d = TTFont(DONOR)
glyf, hmtx = f["glyf"], f["hmtx"]
dglyf, dhmtx = d["glyf"], d["hmtx"]
dcm = d["cmap"].getBestCmap()
order = f.getGlyphOrder()
extra = []


def ensure(name, depth=0):
    if name in glyf.glyphs or name in extra:
        return name
    if name not in dglyf or depth > 6:
        return None
    g = copy.deepcopy(dglyf[name])
    if g.isComposite():
        ok = True
        for c in g.components:
            n = ensure(c.glyphName, depth + 1)
            if n is None:
                ok = False
                break
            c.glyphName = n
        if not ok:
            return None
    glyf.glyphs[name] = g
    if name in dhmtx.metrics:
        hmtx.metrics[name] = dhmtx.metrics[name]
    extra.append(name)
    return name


# 1) 补齐缺失码位
tcm = f["cmap"].getBestCmap()
copied = 0
for code, gname in dcm.items():
    if code in tcm or code < 0x20:
        continue
    n = ensure(gname)
    if n is None:
        continue
    for t in f["cmap"].tables:
        if t.format == 4 and code <= 0xFFFF:
            t.cmap[code] = n
        elif t.format == 12:
            t.cmap[code] = n
    copied += 1
print("补齐码位:", copied, "总字符:", len(f["cmap"].getBestCmap()))

# 2) ⑳ 猫啃品牌 Logo → 文楷正规字形
c20 = 0x2473
cm2 = f["cmap"].getBestCmap()
name20 = cm2.get(c20)
if name20 and c20 in dcm:
    dn = ensure(dcm[c20])
    if dn:
        glyf.glyphs[name20] = copy.deepcopy(glyf.glyphs[dn])
        hmtx.metrics[name20] = hmtx.metrics[dn]
        print("⑳ 已替换")

# 3) 符号区换文楷原生
allmap = f["cmap"].getBestCmap()
replaced = []
for lo, hi in RANGES:
    for code in range(lo, hi + 1):
        if code not in allmap or code not in dcm:
            continue
        if chr(code) in KEEP:
            continue
        tgt = allmap[code]
        n = ensure(dcm[code])
        if not n or n == tgt:
            continue
        glyf.glyphs[tgt] = copy.deepcopy(glyf.glyphs[n])
        gg = glyf.glyphs[tgt]
        try:
            gg.recalcBounds(glyf)
        except Exception:
            pass
        adv0 = hmtx.metrics[tgt][0]
        w = getattr(gg, "xMax", 0) - getattr(gg, "xMin", 1000) + 110
        hmtx.metrics[tgt] = (max(adv0, int(w)), getattr(gg, "xMin", 0))
        replaced.append(chr(code))
print("替换符号 %d 个" % len(replaced))

f.setGlyphOrder(order + extra if extra else order)
f["maxp"].numGlyphs = len(f.getGlyphOrder())
f.save(DST)
c = TTFont(DST)
print("saved", DST, "glyphs", len(c.getGlyphOrder()), "chars", len(c["cmap"].getBestCmap()))
