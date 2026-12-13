# -*- coding: utf-8 -*-
"""
从文泉驿正黑（glyf 轮廓，开源）借用缺失的常用符号字形，挂接到状元笔记楷。
支持复合字形：递归搬运其引用的底层组件轮廓。
说明：借来的符号为黑体轮廓，与楷体汉字风格略有差异，但可正常显示、不再出方框。
"""
import copy, os
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE, "output", "状元笔记楷.ttf")
SOURCE = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

# 待补符号集合
chars = []
chars += [chr(c) for c in range(0x2460, 0x2474)]   # ①–⑳
chars += [chr(c) for c in range(0x3220, 0x3225)]   # ㈠–㈤
chars += [chr(c) for c in range(0x2170, 0x217A)]   # ⅰ–ⅹ
chars += list("★☆○●◎◇◆□■△▲※→←↑↓〓№℡·×÷±≈≤≥≠∞∴∵°℃℅‰『』〔〕〈〉「」﹏﹋")

tf = TTFont(TARGET)
sf = TTFont(SOURCE, fontNumber=0)
t_cmap = tf["cmap"].getBestCmap()
s_cmap = sf["cmap"].getBestCmap()
t_glyf, s_glyf = tf["glyf"], sf["glyf"]
t_hmtx, s_hmtx = tf["hmtx"], sf["hmtx"]

copy_map = {}

def ensure(sname):
    """递归复制源字形到目标，返回目标字形名。"""
    if sname in copy_map:
        return copy_map[sname]
    sg = s_glyf[sname]
    newname = "wsy_" + sname
    if sg.isComposite():
        ng = copy.deepcopy(sg)
        for comp in ng.components:
            comp.glyphName = ensure(comp.glyphName)
        t_glyf[newname] = ng
    else:
        t_glyf[newname] = copy.deepcopy(sg)
    # 同步补 hmtx 度量（含底层组件）
    if newname not in t_hmtx.metrics:
        adv, lsb = s_hmtx.metrics[s_name]
        t_hmtx.metrics[newname] = (adv, lsb)
    copy_map[sname] = newname
    return newname

added, skipped = [], []
for ch in chars:
    code = ord(ch)
    if code in t_cmap:
        continue
    if code not in s_cmap:
        skipped.append(ch); continue
    s_name = s_cmap[code]
    try:
        new_name = ensure(s_name)
    except Exception as e:
        skipped.append(ch); print("搬运失败", ch, e); continue
    for t in tf["cmap"].tables:
        t.cmap[code] = new_name
    adv, lsb = s_hmtx.metrics[s_name]
    t_hmtx.metrics[new_name] = (adv, lsb)
    added.append(ch)

# 重算 maxp 极值
max_points = max_contours = 0
for gn in tf.getGlyphOrder():
    g = t_glyf[gn]
    if g.numberOfContours > 0 and not g.isComposite():
        max_points = max(max_points, len(g.coordinates))
        max_contours = max(max_contours, g.numberOfContours)
mp = tf["maxp"]
mp.maxPoints = max_points
mp.maxContours = max_contours

tf.save(TARGET)
chk = TTFont(TARGET)
print("[补入符号] 共", len(added), "个:", "".join(added))
if skipped:
    print("[跳过] 共", len(skipped), "个:", "".join(skipped))
print("[校验] 目标字符数:", len(chk["cmap"].getBestCmap()))
