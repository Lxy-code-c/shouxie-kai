# -*- coding: utf-8 -*-
"""
以玄冬楷书（XuandongKaishu，马善政楷书拓展，SIL OFL 1.1）为基底构建「状元笔记楷」正式版。
- 从旧马善政成品搬运已补齐的常用符号轮廓（含复合组件递归）与度量
- 重写族名/子族/PS 名，补回原作版权与衍生声明
- 重算平均字宽与 maxp 极值
"""
import copy, os
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC_BASE = os.path.join(BASE, "fonts", "Xuandong.ttf")
SRC_OLD = os.path.join(BASE, "output", "状元笔记楷_7079备份.ttf")
DST = os.path.join(BASE, "output", "状元笔记楷_玄冬基底.ttf")

NEW_FAM = "Zhuangyuan Note Kai"
NEW_FAM_CN = "状元笔记楷"
NEW_SUB = "Regular"
NEW_PS = "ZhuangyuanNoteKai-Regular"
FONT_VERSION = "1.000"

tf = TTFont(SRC_BASE)
of = TTFont(SRC_OLD)

t_cmap = tf["cmap"].getBestCmap()
o_cmap = of["cmap"].getBestCmap()
t_glyf, o_glyf = tf["glyf"], of["glyf"]
t_hmtx, o_hmtx = tf["hmtx"], of["hmtx"]

copy_map = {}

def ensure(sname):
    if sname in copy_map:
        return copy_map[sname]
    og = o_glyf[sname]
    newname = "zx_" + sname
    ng = copy.deepcopy(og)
    if og.isComposite():
        for comp in ng.components:
            comp.glyphName = ensure(comp.glyphName)
    t_glyf[newname] = ng
    if sname in o_hmtx.metrics:
        adv, lsb = o_hmtx.metrics[sname]
        t_hmtx.metrics[newname] = (adv, lsb)
    copy_map[sname] = newname
    return newname

added, skipped = [], []
for code, oname in o_cmap.items():
    if code in t_cmap:
        continue
    try:
        new_name = ensure(oname)
    except Exception as e:
        skipped.append(chr(code)); print("搬运失败", hex(code), e); continue
    for t in tf["cmap"].tables:
        if t.format == 0:
            continue
        t.cmap[code] = new_name
    added.append(chr(code))

# 元数据
name = tf["name"]
DROP = (8, 9, 11, 12)
for rec in list(name.names):
    if rec.nameID in DROP:
        name.names.remove(rec)

def set_name(nid, val, lang=0x409):
    name.setName(val, nid, 3, 1, lang)

set_name(1, NEW_FAM)
set_name(2, NEW_SUB)
set_name(4, f"{NEW_FAM} {NEW_SUB}")
set_name(6, NEW_PS)
set_name(16, NEW_FAM)
set_name(17, NEW_SUB)
set_name(3, f"{FONT_VERSION};ZHUANGYUAN;{NEW_PS}")
set_name(5, f"Version {FONT_VERSION}")
name.setName(NEW_FAM_CN, 1, 3, 1, 0x0804)
name.setName(
    "Copyright Ma Shan Zheng Project Authors; XuandongKaishu (Skr-ZERO), SIL OFL 1.1. "
    "Modified and derived as '" + NEW_FAM_CN + "' under SIL OFL 1.1.",
    0, 3, 1, 0x409,
)

tf["head"].fontRevision = float(FONT_VERSION)
tf["OS/2"].achVendID = "    "

# xAvgCharWidth
adv = []
for ch in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ":
    g = t_cmap.get(ord(ch))
    if g and g in t_hmtx.metrics:
        adv.append(t_hmtx.metrics[g][0])
if adv:
    tf["OS/2"].xAvgCharWidth = round(sum(adv) / len(adv))

# maxp 极值
max_points = max_contours = 0
for gn in tf.getGlyphOrder():
    g = t_glyf[gn]
    if g.numberOfContours > 0 and not g.isComposite():
        max_points = max(max_points, len(g.coordinates))
        max_contours = max(max_contours, g.numberOfContours)
mp = tf["maxp"]
mp.maxPoints = max_points
mp.maxContours = max_contours

os.makedirs(os.path.dirname(DST), exist_ok=True)
tf.save(DST)

chk = TTFont(DST)
print("[完成] 导出:", DST)
print("[补入符号] 共", len(added), "个:", "".join(added))
if skipped:
    print("[跳过]:", "".join(skipped))
print("[校验] 字符数:", len(chk["cmap"].getBestCmap()))
