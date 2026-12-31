# -*- coding: utf-8 -*-
"""v4.1 笔重修正：在已合成的 v4.000 字形上再叠加一层描边并集（提笔重），
可选整体放大字面（绕字身中心 k 倍，字宽不变，只让字更大更紧）。

用法: python3 rebuild_weight.py <源ttf> <目标ttf> <d_extra> <k>
      d_extra: 额外描边半宽（/1000 em，0 = 不加粗）
      k:       字面缩放倍数（1.0 = 不变）

为什么不用 build_hand.py 的 d 参数：那条管线把笔画加粗与坐标缩放混在一次变换里，
且会同时放大字宽（adv），字面率不变；这里单独控制「相对笔重」与「字面大小」两个维度。
"""
import sys, time
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
import pathops

CENTER_Y = 500.0


def run(src, dst, d, k):
    f = TTFont(src)
    glyf, hmtx = f["glyf"], f["hmtx"]
    gs = f.getGlyphSet()
    ok = cmp_ = skip = fail = 0
    t0 = time.time()
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.numberOfContours == 0:
            skip += 1
            continue
        adv = hmtx.metrics[gn][0]
        cx = adv / 2.0
        if g.isComposite():
            for c in g.components:
                c.x = int(round(cx + (c.x - cx) * k))
                c.y = int(round(CENTER_Y + (c.y - CENTER_Y) * k))
            g.recalcBounds(glyf)
            hmtx.metrics[gn] = (adv, g.xMin)
            cmp_ += 1
            continue
        try:
            p = pathops.Path()
            gs[gn].draw(p.getPen())
            if d > 0:
                band = pathops.Path()
                band.addPath(p)
                band.stroke(2 * d, pathops.LineCap.BUTT_CAP,
                            pathops.LineJoin.ROUND_JOIN, 3.0)
                band.convertConicsToQuads(0.5)
                p = pathops.op(p, band, pathops.PathOp.UNION,
                               fix_winding=True, keep_starting_points=False)
                p.convertConicsToQuads(0.5)
            tt = TTGlyphPen(gs)
            p.draw(tt)
            g2 = tt.glyph()
            if getattr(g2, "coordinates", None):
                g2.coordinates = GlyphCoordinates(
                    [(int(round(cx + (x - cx) * k)), int(round(CENTER_Y + (y - CENTER_Y) * k)))
                     for x, y in g2.coordinates])
            g2.recalcBounds(glyf)
            glyf[gn] = g2
            hmtx.metrics[gn] = (adv, g2.xMin)
            ok += 1
        except Exception:
            fail += 1
    f.save(dst)
    print("d=%.1f k=%.2f ok=%d composite=%d skip=%d fail=%d %.1fs -> %s"
          % (d, k, ok, cmp_, skip, fail, time.time() - t0, dst))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
