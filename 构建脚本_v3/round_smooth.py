# -*- coding: utf-8 -*-
"""把字形轮廓做圆润化：等距重采样 → Chaikin 角切削 → Catmull-Rom 重构为平滑曲线。"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

SAMPLES = 3      # 每段三次贝塞尔采样数
U = 0.36         # Chaikin 切削比例（0.25 附近柔和，0.5 为强平滑）


def sample_cubic(p0, c1, c2, p3, n):
    out = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * c1[0] + 3 * mt * (t ** 2) * c2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * c1[1] + 3 * mt * (t ** 2) * c2[1] + (t ** 3) * p3[1]
        out.append((x, y))
    return out


def chaikin(pts, u=U):
    n = len(pts)
    res = []
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        res.append(((1 - u) * a[0] + u * b[0], (1 - u) * a[1] + u * b[1]))
        res.append((u * a[0] + (1 - u) * b[0], u * a[1] + (1 - u) * b[1]))
    return res


def smooth_glyph(path_segs):
    """path_segs: RecordingPen.value 列表；返回 [(points, closed)]"""
    contours, cur = [], None
    start = pt = None
    for op, args in path_segs:
        if op == "moveTo":
            if cur:
                contours.append(cur)
            start = pt = args[0]
            cur = [pt]
        elif op == "lineTo":
            pt = args[0]
            cur.append(pt)
        elif op in ("curveTo", "qCurveTo") and args and args[0] is not None:
            if len(args) == 3:
                p0, c1, c2, p3 = pt, args[0], args[1], args[2]
                cur.extend(sample_cubic(p0, c1, c2, p3, SAMPLES))
                pt = p3
            else:
                pt = args[-1]
                cur.append(pt)
        elif op == "closePath":
            contours.append(cur)
            cur = None
    if cur:
        contours.append(cur)
    return contours


def rebuild(points, pen):
    n = len(points)
    if n < 3:
        return
    pts = [points[i] for i in range(n)]
    pen.moveTo(pts[0])
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        pen.curveTo(c1, c2, p2)
    pen.closePath()


def run(src, dst, rounds=1):
    f = TTFont(src)
    glyf = f["glyf"]
    gs = f.getGlyphSet()
    ok = skip = 0
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        nc = getattr(g, "numberOfContours", 0)
        if nc <= 0 or g.isComposite():
            skip += 1
            continue
        try:
            rp = RecordingPen()
            gs[gn].draw(Qu2CuPen(rp, 1.0, reverse_direction=True))
            cons = smooth_glyph(rp.value)
            tt = TTGlyphPen(None)
            cu = Cu2QuPen(tt, 1.9, reverse_direction=True)
            for c in cons:
                pts = c
                for _ in range(rounds):
                    if len(pts) >= 3:
                        pts = chaikin(pts)
                rebuild(pts, cu)
            g2 = tt.glyph()
            g2.recalcBounds(glyf)
            glyf[gn] = g2
            ok += 1
        except Exception as e:
            skip += 1
    f.save(dst)
    print("round ok=%d skip=%d -> %s" % (ok, skip, dst))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
