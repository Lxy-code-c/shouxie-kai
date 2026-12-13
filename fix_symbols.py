# -*- coding: utf-8 -*-
"""把符号区的字形统一换成文楷原生楷体符号（标点、圈码、数学、图形、箭头等）。"""
import copy, os
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "output", "状元笔记楷_圆润版.ttf")
DONOR = os.path.join(BASE, "output", "状元笔记楷_文楷加粗.ttf")
TMP = os.path.join(BASE, "output", "_tmp_sym.ttf")

RANGES = [(0x00A0, 0x00BF), (0x2000, 0x206F), (0x2070, 0x209F),
          (0x20A0, 0x20BF), (0x2100, 0x214F), (0x2150, 0x218F),
          (0x2190, 0x21FF), (0x2200, 0x22FF), (0x2300, 0x23FF),
          (0x2460, 0x24FF), (0x25A0, 0x25FF), (0x2600, 0x26FF),
          (0x2700, 0x27BF), (0x3000, 0x303F), (0xFE10, 0xFE1F),
          (0xFE30, 0xFE4F), (0xFF01, 0xFF0F), (0xFF1A, 0xFF20),
          (0xFF3B, 0xFF40), (0xFF5B, 0xFF65)]
KEEP = set("!\"'(),.:;?@[]`{}")  # 半角 ASCII 标点保留手写款

f = TTFont(SRC); d = TTFont(DONOR)
glyf, hmtx = f["glyf"], f["hmtx"]
dglyf, dhmtx = d["glyf"], d["hmtx"]
dcm = d["cmap"].getBestCmap()
allmap = f["cmap"].getBestCmap()
order = f.getGlyphOrder()
extra = []


def ensure(name, depth=0):
    if name in glyf.glyphs or name in extra:
        return name
    if name not in dglyf or depth > 6:
        return None
    g = copy.deepcopy(dglyf[name])
    if g.isComposite():
        for c in g.components:
            n = ensure(c.glyphName, depth + 1)
            if n is None:
                return None
            c.glyphName = n
    glyf.glyphs[name] = g
    if name in dhmtx.metrics:
        hmtx.metrics[name] = dhmtx.metrics[name]
    extra.append(name)
    return name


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
f.save(TMP)
os.replace(TMP, SRC)
c = TTFont(SRC)
print("已回写，总字形", len(c.getGlyphOrder()), "字符", len(c["cmap"].getBestCmap()))
