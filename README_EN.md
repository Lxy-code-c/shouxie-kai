# Shouxie Kai · 手写楷

A Chinese handwritten-style Kai typeface rebuilt at the outline level: ballpoint-pen texture, rounded strokes, natural slant, native Kai punctuation and complete symbol coverage.

![Annotation sample](样张/批注样张.png)

## What it is

| Item | Detail |
|---|---|
| Skeleton | MaokenYingBiKaiShuJ (猫啃网 / 随峰体), SIL OFL 1.1 — pen handwriting, no brush-style heavy corners |
| Rounding | Resample → Chaikin corner cutting (u=0.36) → Catmull-Rom rebuild → quadratic fitting |
| Weight | pathops stroke union, +7.5/1000 em (true outline emboldening, not faux bold) |
| Metrics | 1.05× scale, +3% vertical, 4° slant |
| Punctuation | Comma, full stop, semicolon, enumeration comma, quotes, ellipsis, dash — native Kai forms |
| Symbols | ①–⑳, ㈠–㈢, Roman numerals, math, arrows, geometric shapes, ✓✗, ™©®℡, °§¶†‡ — 186 symbols unified |
| Coverage | **43,509 characters**, all 20,992 CJK Unified Ideographs; rare glyphs fall back to LXGW WenKai |
| File | 56.8 MB · 47,326 glyphs · Version 3.300 · family `Shouxie Kai / 手写楷` |

## Install

- **Windows** — right-click `手写楷.ttf` → Install → restart Word / WPS → search "手写楷"
- **macOS** — double-click → Font Book → Install Font
- **Web** — use `web/手写楷.woff2` (19 MB) with `@font-face`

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
python3 scale_glyphs.py base.ttf mk_s105.ttf 1.05      # scale
python3 round_smooth.py mk_s105.ttf mk_r.ttf 1          # round corners (bigger U = rounder)
python3 build_hand.py   mk_r.ttf out.ttf 7.5 1.0 1.03 0.04   # bold + vertical + slant
python3 finalize_v3.py                                  # fill 39,347 code points, metadata
python3 fix_symbols.py                                  # swap 186 symbols to native Kai
python3 rename_fix.py   out.ttf 手写楷.ttf               # naming + metric audit
```

## Engineering fixes included

| Issue | Fix |
|---|---|
| Bold fallback blew out counters (`口` showed a gap) | Retry union with decreasing stroke width (0.7d → 0.5d → 0.3d) |
| Symbol advances too narrow, arrows overlapped | `adv = max(old, ink width + 110)` on replacement |
| Format 4 cmap overflow on non-BMP code points | BMP-only format 4 + full format 12 |
| Broken `vmtx` table blocked every subsetting tool | Removed `vmtx` / `vhea` |
| 39,297 glyphs had `hmtx.lsb ≠ xMin` (horizontal drift in Word) | Recalculated `lsb = xMin` for all glyphs |
| Outline smoothing ballooned the file to 65 MB | Samples 5→3, Cu2Qu error 0.6→1.9 → 56.8 MB |

## License

- Base: MaokenYingBiKaiShuJ (猫啃网, based on 随峰体) — SIL OFL 1.1
- Fallback: LXGW WenKai / Klee One — SIL OFL 1.1
- This derivative is under **SIL Open Font License 1.1** (see `LICENSE.txt`). Free to use, modify, embed and redistribute — the font file itself may **not** be sold on its own, and copyright notices must be kept.

Online preview: <https://lxy-code-c.github.io/shouxie-kai/>
