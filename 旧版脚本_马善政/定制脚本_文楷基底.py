# -*- coding: utf-8 -*-
"""
以霞鹜文楷 GB Lite（SIL OFL 1.1）为基底构建美化版「状元笔记楷」。
- 保留原作者版权与许可证，追加衍生说明
- 重写族名/子族/PS 名，移除原作者厂商与网址记录
- 重算平均字宽与 maxp 极值
"""
import os
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "fonts", "LXGWWenKaiGB.ttf")
DST = os.path.join(BASE, "output", "状元笔记楷_文楷基底.ttf")

NEW_FAM = "Zhuangyuan Note Kai"
NEW_FAM_CN = "状元笔记楷"
NEW_SUB = "Regular"
NEW_PS = "ZhuangyuanNoteKai-Regular"
FONT_VERSION = "1.000"
DROP_NAME_IDS = (8, 9, 11, 12)

f = TTFont(SRC)
name = f["name"]

# 移除原作者厂商/网址记录（版权 ID0 与许可 ID13 保留）
for rec in list(name.names):
    if rec.nameID in DROP_NAME_IDS:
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

# 版权：保留原作者，追加衍生说明
orig = name.getDebugName(0) or "LXGW WenKai Project Authors"
name.setName(
    f"{orig} Modified and derived as '{NEW_FAM_CN}' under SIL OFL 1.1.",
    0, 3, 1, 0x409,
)

# 头部 / OS/2 同步
f["head"].fontRevision = float(FONT_VERSION)
f["OS/2"].achVendID = "    "

# 重算 xAvgCharWidth（拉丁+数字平均字宽）
cmap = f["cmap"].getBestCmap()
hmtx = f["hmtx"]
adv = []
for ch in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ":
    g = cmap.get(ord(ch))
    if g and g in hmtx.metrics:
        adv.append(hmtx.metrics[g][0])
if adv:
    f["OS/2"].xAvgCharWidth = round(sum(adv) / len(adv))

# 重算 maxp 极值
glyf = f["glyf"]
max_points = max_contours = 0
for gn in f.getGlyphOrder():
    g = glyf[gn]
    if g.numberOfContours > 0 and not g.isComposite():
        max_points = max(max_points, len(g.coordinates))
        max_contours = max(max_contours, g.numberOfContours)
mp = f["maxp"]
mp.maxPoints = max_points
mp.maxContours = max_contours

os.makedirs(os.path.dirname(DST), exist_ok=True)
f.save(DST)

chk = TTFont(DST)
print("[完成] 导出:", DST)
print("[校验] 字符数:", len(chk["cmap"].getBestCmap()))
