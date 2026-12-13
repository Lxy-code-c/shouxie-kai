# -*- coding: utf-8 -*-
"""真·轻微加粗：pathops 沿轮廓描边后与原轮廓并集，得到外扩 d 的单位字形；可同时横向缩放。"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
import pathops
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates


def embolden(src, dst, d=3.0, xscale=1.0, tol=0.5):
    f = TTFont(src)
    glyf = f["glyf"]
    gs = f.getGlyphSet()
    ok = skip = 0
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.numberOfContours <= 0 or g.isComposite():
            skip += 1
            continue
        try:
            orig = pathops.Path()
            gs[gn].draw(orig.getPen())
            if not list(orig.contours):
                skip += 1
                continue
            band = pathops.Path()
            band.addPath(orig)
            band.stroke(2 * d, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4.0)
            band.convertConicsToQuads(tol)
            out = pathops.op(orig, band, pathops.PathOp.UNION,
                             fix_winding=True, keep_starting_points=False)
            out.convertConicsToQuads(tol)
            tt = TTGlyphPen(gs)
            out.draw(tt)
            g2 = tt.glyph()
            if xscale != 1.0 and getattr(g2, "coordinates", None):
                g2.coordinates = GlyphCoordinates(
                    [(int(round(x * xscale)), y) for x, y in g2.coordinates])
            g2.recalcBounds(glyf)
            glyf[gn] = g2
            ok += 1
        except Exception as e:
            skip += 1
    f.save(dst)
    print("done ok=%d skip=%d" % (ok, skip))


if __name__ == "__main__":
    embolden(sys.argv[1], sys.argv[2], float(sys.argv[3]),
             float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
