# -*- coding: utf-8 -*-
"""
状元笔记楷 —— 基于 Ma Shan Zheng（SIL OFL 1.1）的参数化衍生定制脚本
修复要点：
  - 清理死导入、硬编码路径，补输入校验与异常处理
  - 复合字形组件随 SX/SY 同步变换，避免与独立字形变形不一致
  - 重写 name 表：移除原厂商商标/网址残留，更新版本/唯一标识/PS 名
  - 保留原作者版权，并追加衍生修改声明（OFL 合规）
  - 导出后做字符数一致性断言
"""
import os
import sys
from fontTools.ttLib import TTFont

# ---------- 配置 ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE_DIR, "fonts", "MaShanZheng-Regular.ttf")
OUT_DIR = os.path.join(BASE_DIR, "output")
DST = os.path.join(OUT_DIR, "状元笔记楷.ttf")

# 字形变换参数（端正版：不缩放、不倾斜）
SX = 1.00    # 横向缩放
SY = 1.00    # 纵向缩放
SHEAR = 0.00 # 横向右倾

NEW_FAM = "Zhuangyuan Note Kai"
NEW_FAM_CN = "状元笔记楷"
NEW_SUB = "Regular"
NEW_PS = "ZhuangyuanNoteKai-Regular"
FONT_VERSION = "1.000"
VENDOR = "    "  # achVendID 置空，不复用原厂商代码

# 需要从衍生字体中移除的原厂商专有标识（保留原作者版权 ID0）
DROP_NAME_IDS = (7, 8, 9, 11, 12)


def transform(x, y):
    nx = x * SX + SHEAR * y
    ny = y * SY
    return round(nx), round(ny)


def main():
    if not os.path.isfile(SRC):
        sys.exit(f"[错误] 基底字体不存在: {SRC}")
    os.makedirs(OUT_DIR, exist_ok=True)

    f = TTFont(SRC)
    glyf = f["glyf"]
    base_chars = len(f["cmap"].getBestCmap())

    # 1) 独立轮廓字形坐标变换
    for gname in glyf.keys():
        g = glyf[gname]
        if g.isComposite():
            # 复合字形：组件偏移随缩放同步（修复原先整体跳过导致的不一致）
            for c in g.components:
                c.x = round(c.x * SX)
                c.y = round(c.y * SY)
            continue
        if g.numberOfContours <= 0:
            continue
        coords = g.coordinates
        for i, (x, y) in enumerate(coords):
            coords[i] = transform(x, y)

    # 2) 重算边界框并规整为整数
    for gn in glyf.keys():
        g = glyf[gn]
        if g.numberOfContours > 0 and not g.isComposite():
            g.recalcBounds(glyf)
        for attr in ("xMin", "xMax", "yMin", "yMax"):
            v = getattr(g, attr, None)
            if isinstance(v, float):
                setattr(g, attr, int(round(v)))

    # 3) 水平度量同步
    hmtx = f["hmtx"]
    for gn, (adv, lsb) in hmtx.metrics.items():
        hmtx.metrics[gn] = (round(adv * SX), round(lsb * SX))

    # 4) 重写 name 表
    name = f["name"]
    # 先删除残留的原厂商商标 / 设计师 / 官网记录
    for rec in list(name.names):
        if rec.nameID in DROP_NAME_IDS:
            name.names.remove(rec)

    def set_name(nid, val, plat=3, lang=0x409):
        name.setName(val, nid, plat, 1, lang)

    set_name(1, NEW_FAM)
    set_name(2, NEW_SUB)
    set_name(4, f"{NEW_FAM} {NEW_SUB}")
    set_name(6, NEW_PS)
    set_name(16, NEW_FAM)
    set_name(17, NEW_SUB)
    set_name(3, f"{FONT_VERSION};ZHUANGYUAN;{NEW_PS}")
    set_name(5, f"Version {FONT_VERSION}")
    # 中文名配简体中文语言区
    name.setName(NEW_FAM_CN, 1, 3, 1, 0x0804)

    # 版权：保留原作者声明，追加衍生说明（OFL 要求）
    orig_cr = name.getDebugName(0) or "Ma Shan Zheng Project Authors"
    name.setName(
        f"Copyright 2018 The Ma Shan Zheng Project Authors. "
        f"Modified and derived as '{NEW_FAM_CN}' under SIL OFL 1.1.",
        0, 3, 1, 0x409,
    )
    # 许可证文本保留
    if name.getDebugName(13) is None:
        name.setName(
            "Licensed under the SIL Open Font License, Version 1.1.",
            13, 3, 1, 0x409,
        )

    # 5) 头部与 OS/2 元数据同步
    f["head"].fontRevision = float(FONT_VERSION)
    f["OS/2"].achVendID = VENDOR

    # 6) 保存
    f.save(DST)

    # 7) 导出后校验：字符数不得少于基底
    chk = TTFont(DST)
    new_chars = len(chk["cmap"].getBestCmap())
    assert new_chars >= base_chars, f"字符数减少: {base_chars} -> {new_chars}"
    print(f"[完成] 导出: {DST}")
    print(f"[校验] 字符数 {base_chars} -> {new_chars}（一致）")


if __name__ == "__main__":
    main()
