# Zhuangyuan Note Kai · 状元笔记楷

A Chinese handwriting-style typeface built to reproduce the **red-pen annotation hand** found in Chinese study-guide books (*Zhuangyuan Yuwen Biji*). Every outline was actually modified — rounded, emboldened, slanted, punctuation replaced, 43,509 characters covered.

![Original vs. our font](样张/原图与成品对比.png)

## What it is

| Item | Detail |
|---|---|
| Skeleton | MaokenYingBiKaiShuJ (猫啃网 / 随峰体), SIL OFL 1.1 — ballpoint-pen handwriting, no brush-style heavy corners |
| Rounding | Resample → Chaikin corner cutting (u=0.36) → Catmull-Rom rebuild → quadratic fitting |
| Weight | pathops stroke-union, +7.5/1000 em (true outline emboldening, not faux bold) |
| Metrics | 1.05× scale, +3% vertical, 4° slant |
| Punctuation | Comma, full stop, semicolon, enumeration comma, quotes, ellipsis, dash — all native Kai forms |
| Symbols | ①–⑳, ㈠–㈢, Roman numerals, math, arrows, geometric shapes, ✓✗, ™©®℡, °§¶†‡ — 186 symbols unified |
| Coverage | **43,509 characters**, all 20,992 CJK Unified Ideographs, rare glyphs fall back to LXGW WenKai |
| File | 56.8 MB · 47,326 glyphs · Version 3.200 |

## Install

- **Windows** — right-click `状元笔记楷.ttf` → Install → restart Word / WPS → search "状元笔记楷"
- **macOS** — double-click → Font Book → Install Font
- **Web** — use `web/状元笔记楷.woff2` (19 MB, no installation needed)

## Recommended typography

| Setting | Value |
|---|---|
| Size | 10.5 pt body / 9 pt annotation |
| Line height | 1.4 |
| Annotation color | `rgb(214, 8, 36)` |
| Body color | `#1E1E1E` |
| Bold | Off — the font already carries one emboldening pass |

## Rebuild from source

```bash
python3 scale_glyphs.py base.ttf mk_s105.ttf 1.05     # scale
python3 round_smooth.py mk_s105.ttf mk_r.ttf 1         # round corners
python3 build_hand.py   mk_r.ttf out.ttf 7.5 1.0 1.03 0.04   # bold + vertical + slant
python3 finalize_v3.py                                 # fill 39,347 code points, metadata
python3 fix_symbols.py                                 # swap 186 symbols to native Kai
```

Raise `U` in `round_smooth.py` (0.36 → 0.42) for rounder shapes, lower to 0.28 for squarer.

## Honest limits

1. The original book uses a **custom scanned handwriting font owned by the publisher**; it is not public, so a 100% match is impossible with any open font.
2. About 7,600 common characters are true handwritten outlines; very rare characters fall back to LXGW WenKai — slightly different flavor but fully rendered and printable.
3. Emboldening is an outline offset, so the internal stroke-taper of real pen pressure is not reproduced.

## License

- Base: MaokenYingBiKaiShuJ (猫啃网, based on 随峰体) — SIL OFL 1.1
- Fallback: LXGW WenKai / Klee One — SIL OFL 1.1
- This derivative is under **SIL Open Font License 1.1** (see `LICENSE.txt`).
  Free to use, modify, embed and redistribute — the font file itself may **not** be sold on its own, and copyright notices must be kept.

Online preview: <https://lxy-code-c.github.io/zhuangyuan-note-kai/>
