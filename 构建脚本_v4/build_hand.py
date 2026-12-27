# -*- coding: utf-8 -*-
"""手写版字库合成：猫啃硬笔楷（×1.05 已做）+ 轮廓加粗 + 纵向拉伸 + 轻微右倾，度量同步修正。"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
import pathops


def build(src, dst, d=7.5, xs=1.0, ys=1.03, sh=0.05, tol=0.4):
    f = TTFont(src)
    glyf, hmtx = f["glyf"], f["hmtx"]
    gs = f.getGlyphSet()
    ok = skip = 0
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.numberOfContours == 0:
            skip += 1
            continue
        if g.isComposite():
            for c in g.components:
                c.x = int(round((c.x) * xs + sh * (c.y * ys)))
                c.y = int(round(c.y * ys))
            g.recalcBounds(glyf)
            adv = hmtx.metrics[gn][0]
            hmtx.metrics[gn] = (int(round(adv * ys)), g.xMin)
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
            band.stroke(2 * d, pathops.LineCap.BUTT_CAP,
                        pathops.LineJoin.ROUND_JOIN, 4.0)
            band.convertConicsToQuads(tol)
            out = pathops.op(orig, band, pathops.PathOp.UNION,
                             fix_winding=True, keep_starting_points=False)
            out.convertConicsToQuads(tol)
            tt = TTGlyphPen(gs)
            out.draw(tt)
            g2 = tt.glyph()
            if getattr(g2, "coordinates", None):
                g2.coordinates = GlyphCoordinates(
                    [(int(round(x * xs + sh * (y * ys))), int(round(y * ys)))
                     for x, y in g2.coordinates])
            g2.recalcBounds(glyf)
            glyf[gn] = g2
            adv = hmtx.metrics[gn][0]
            if gn != ".notdef":
                add = 2 * d * (1 + sh)
                hmtx.metrics[gn] = (int(round(adv * xs + add)), g2.xMin)
            ok += 1
        except Exception:
            done = False
            for dd in (d * 0.7, d * 0.5, d * 0.3):
                try:
                    orig2 = pathops.Path()
                    gs[gn].draw(orig2.getPen())
                    band2 = pathops.Path(); band2.addPath(orig2)
                    band2.stroke(2 * dd, pathops.LineCap.BUTT_CAP,
                                 pathops.LineJoin.ROUND_JOIN, 4.0)
                    band2.convertConicsToQuads(tol)
                    out2 = pathops.op(orig2, band2, pathops.PathOp.UNION,
                                      fix_winding=True, keep_starting_points=False)
                    out2.convertConicsToQuads(tol)
                    tt2 = TTGlyphPen(gs)
                    out2.draw(tt2)
                    g3 = tt2.glyph()
                    g3.coordinates = GlyphCoordinates(
                        [(int(round(x * xs + sh * (y * ys))), int(round(y * ys)))
                         for x, y in g3.coordinates])
                    g3.recalcBounds(glyf)
                    glyf[gn] = g3
                    adv = hmtx.metrics[gn][0]
                    hmtx.metrics[gn] = (int(round(adv * xs + 2 * dd)), g3.xMin)
                    ok += 1
                    done = True
                    break
                except Exception:
                    continue
            if not done:
                try:
                    from fontTools.pens.recordingPen import RecordingPen
                    rec = RecordingPen(); gs[gn].draw(rec)
                    tt = TTGlyphPen(gs)
                    for op, args in rec.value:
                        if op in ("moveTo", "lineTo"):
                            x, y = args[0]
                            getattr(tt, op)((int(round(x * xs + sh * (y * ys))),
                                             int(round(y * ys))))
                        elif op in ("qCurveTo", "curveTo"):
                            pts = [(int(round(x * xs + sh * (y * ys))), int(round(y * ys)))
                                   for (x, y) in args]
                            getattr(tt, op)(*pts)
                        elif op == "closePath":
                            tt.closePath()
                    g4 = tt.glyph(); g4.recalcBounds(glyf)
                    glyf[gn] = g4
                    adv = hmtx.metrics[gn][0]
                    hmtx.metrics[gn] = (int(round(adv * xs)), g4.xMin)
                    ok += 1
                except Exception:
                    skip += 1
            continue

    f.save(dst)
    print("build ok=%d skip=%d -> %s" % (ok, skip, dst))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], float(sys.argv[3]),
          float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]))
