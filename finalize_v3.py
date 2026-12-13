# -*- coding: utf-8 -*-
"""手写版正式化：① 用文楷补齐猫啃缺失的全部码位（递归复制组件）② 修正 ⑳ 猫啃 Logo
③ 重写 name 表、版本号、厂商、度量极值。"""
import copy, os, sys
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "output", "hand_final.ttf")
DONOR = os.path.join(BASE, "output", "状元笔记楷_文楷加粗.ttf")
DST = os.path.join(BASE, "output", "状元笔记楷_圆润版.ttf")

FAM, FAMCN, PS, VER = ("Zhuangyuan Note Kai", "状元笔记楷",
                       "ZhuangyuanNoteKai-Regular", "3.200")

f = TTFont(SRC)
d = TTFont(DONOR)
glyf, hmtx = f["glyf"], f["hmtx"]
dglyf, dhmtx = d["glyf"], d["hmtx"]
dcm = d["cmap"].getBestCmap()


def ensure(name, depth=0):
    """把 donor 字形（含复合组件）递归搬入目标字体，返回最终可用字形名。"""
    if name in glyf:
        return name
    if name == ".notdef" or depth > 6:
        return None
    if name not in dglyf:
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
    glyf[name] = g
    if name in dhmtx.metrics:
        hmtx.metrics[name] = dhmtx.metrics[name]
    return name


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

# ⑳ 在猫啃里是品牌 Logo，用文楷正规字形替换
c20 = 0x2473
name20 = f["cmap"].getBestCmap().get(c20)
if name20 and c20 in dcm:
    dn = ensure(dcm[c20])
    if dn:
        glyf[name20] = copy.deepcopy(glyf[dn])
        hmtx.metrics[name20] = hmtx.metrics[dn]
        print("⑳ 已替换")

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
name.setName(FAMCN, 4, 3, 1, 0x0804)
name.setName(FAMCN + " Regular", 16, 3, 1, 0x0804)
name.setName(FAMCN + " Regular", 17, 3, 1, 0x0804)
name.setName(
    "Copyright (c) 2022 Maoken (猫啃网), MaokenYingBiKaiShuJ, based on 随峰体 by 阿坤. "
    "SIL Open Font License 1.1. Modified 2026 (scaled 1.05, outline embolden 7.5/1000em, "
    "y 1.03, slant 5%) and extended with glyphs from LXGW WenKai (OFL 1.1, Klee One). "
    "Derivative name: 状元笔记楷 / Zhuangyuan Note Kai.", 0, 3, 1, 0x409)
name.setName("猫啃网 Maoken / 随峰体 阿坤 / LXGW WenKai 落霞孤鹜", 7, 3, 1, 0x409)

# 确保存在支持 BMP 以外码位的 format 12 子表
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
allmap = f["cmap"].getBestCmap()
if not any(t.format == 12 for t in f["cmap"].tables):
    sub = CmapSubtable.newSubtable(12)
    sub.platformID, sub.platEncID, sub.language, sub.format = 3, 10, 0, 12
    sub.cmap = dict(allmap)
    f["cmap"].tables.append(sub)
    print("新增 format12 子表")
for t in f["cmap"].tables:
    if t.format == 12 and len(t.cmap) < len(allmap):
        t.cmap = dict(allmap)

f["head"].fontRevision = float(VER)
f["OS/2"].achVendID = "    "

cm2 = f["cmap"].getBestCmap()
adv = [hmtx.metrics[cm2[ord(c)]][0] for c in
       "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "
       if ord(c) in cm2 and cm2[ord(c)] in hmtx.metrics]
if adv:
    f["OS/2"].xAvgCharWidth = round(sum(adv) / len(adv))

npts = ncon = ncomp = 0
for g in glyf.glyphs.values():
    nc = getattr(g, "numberOfContours", 0)
    if nc > 0 and not g.isComposite():
        npts = max(npts, len(g.coordinates))
        ncon = max(ncon, nc)
    elif getattr(g, "isComposite", None) and g.isComposite() and hasattr(g, "components"):
        ncomp = max(ncomp, len(g.components))
f["maxp"].maxPoints = npts
f["maxp"].maxContours = ncon
f["maxp"].maxComponentElements = max(f["maxp"].maxComponentElements, ncomp)
f["maxp"].numGlyphs = len(f.getGlyphOrder())

f.save(DST)
c = TTFont(DST)
print("saved", DST, "glyphs", len(c.getGlyphOrder()), "chars", len(c["cmap"].getBestCmap()))
