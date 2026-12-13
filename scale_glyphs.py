# -*- coding: utf-8 -*-
"""字形按 em 放大（以字宽中心+基线为基准），并可选把步进补齐到 1000。"""
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates


def scale_glyphs(src, dst, k=1.45, adv=0):
    f = TTFont(src)
    glyf = f["glyf"]
    hmtx = f["hmtx"]
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.numberOfContours == 0:
            continue
        if g.isComposite():
            for c in g.components:
                c.x = int(round(c.x * k))
                c.y = int(round(c.y * k))
            g.recalcBounds(glyf)
            continue
        a = hmtx.metrics[gn][0] if gn in hmtx.metrics else 1000
        cx = a / 2.0
        g.coordinates = GlyphCoordinates(
            [(int(round(cx + (x - cx) * k)), int(round(y * k))) for x, y in g.coordinates])
        g.recalcBounds(glyf)
        if adv:
            lsb = g.xMin
            hmtx.metrics[gn] = (adv, lsb)
    f.save(dst)
    print("done", dst)


if __name__ == "__main__":
    scale_glyphs(sys.argv[1], sys.argv[2],
                 float(sys.argv[3]) if len(sys.argv) > 3 else 1.45,
                 int(sys.argv[4]) if len(sys.argv) > 4 else 0)
