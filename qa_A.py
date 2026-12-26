# -*- coding: utf-8 -*-
"""极端/体检：cmap 一致性、字形存在性、复合组件、步进、极值、符号覆盖、缺字渲染。"""
import sys
from fontTools.ttLib import TTFont

P = sys.argv[1]
f = TTFont(P)
glyf, hmtx = f["glyf"], f["hmtx"]
cm = f["cmap"].getBestCmap()
order = set(f.getGlyphOrder())

report = []
def log(k, v): report.append((k, v))

# 1) cmap 子表一致性
for t in f["cmap"].tables:
    if t.format == 4:
        over = [c for c in t.cmap if c > 0xFFFF]
        log(f"cmap-fmt4 超BMP", len(over))
best = f["cmap"].getBestCmap()
for t in f["cmap"].tables:
    if t.format == 12:
        log("cmap-fmt12 条数", len(t.cmap))
log("cmap 总字符", len(best))

# 2) 码位字形存在
missing_g = [c for c, g in best.items() if g not in glyf.glyphs]
log("码位指向缺失字形", len(missing_g))

# 3) 复合组件解析
bad_comp = []
for gn in f.getGlyphOrder():
    g = glyf[gn]
    if g.isComposite():
        for c in g.components:
            if c.glyphName not in glyf.glyphs:
                bad_comp.append((gn, c.glyphName))
log("复合组件缺失", len(bad_comp))

# 4) 步进：非组合标记步进应 >0
comb = set(range(0x0300, 0x036F)) | {0x2BE, 0x20D0, 0x20F0}
zero = []
for c, gn in best.items():
    adv = hmtx.metrics[gn][0]
    if adv <= 0 and c not in comb:
        zero.append((hex(c), gn))
log("非组合标记零步进", len(zero))
log("零步进样例", zero[:6])

# 5) 极值
xs = [(g.xMin, g.xMax) for g in glyf.glyphs.values() if g.numberOfContours > 0 and not g.isComposite()]
if xs:
    log("xMin 最左", min(a for a, _ in xs))
    log("xMax 最右", max(b for _, b in xs))

# 6) 符号覆盖抽查
syms = "；，。？！：、“”‘’……——《》【】（）①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳ⅠⅡⅢ＋－×÷±≈≤≥≠∞∑√％‰℃←↑→↓↔★☆○●◇◆□■△▲※✓✔✗✘™©®℡°§¶†‡•·№"
miss = [ch for ch in syms if ord(ch) not in best]
log("符号缺失", miss if miss else "无")

# 7) 名称表
log("族名", f["name"].getDebugName(1))
log("PS名", f["name"].getDebugName(6))
log("版本", f["name"].getDebugName(5))
log("vmtx", "vmtx" in f)

for k, v in report:
    print(f"{k}: {v}")
