# Shouxie Kai · 手写楷

A neat, rounded Chinese Kai typeface rebuilt at the outline level: ballpoint-pen texture, rounded terminals and corners, kept upright with no slant, native Kai punctuation and complete symbol coverage.

![Annotation sample](样张/批注样张.png)

## What it is

| Item | Detail |
|---|---|
| Skeleton | MaokenYingBiKaiShuJ (猫啃网 / 随峰体), SIL OFL 1.1 — pen handwriting, no brush-style heavy corners |
| Rounding | Resample → Chaikin corner cutting (u=0.36) → Catmull-Rom rebuild → quadratic fitting |
| Weight | pathops stroke union, +7.5/1000 em (true outline emboldening, not faux bold) |
| Metrics | Upright, no slant, no vertical stretch |
| Punctuation | Comma, full stop, semicolon, enumeration comma, quotes, ellipsis, dash — native Kai forms |
| Symbols | ①–⑳, ㈠–㈢, Roman numerals, math, arrows, geometric shapes, ✓✗, ™©®℡, °§¶†‡ — 186 symbols unified |
| Coverage | **43,508 characters**, common CJK ideographs covered; rare glyphs fall back to LXGW WenKai |
| File | ~51 MB · 47,326 glyphs · Version 3.500 · family `Shouxie Kai / 手写楷` |

## Install

- **Windows** — right-click `手写楷.ttf` → Install → restart Word / WPS → search "手写楷"
- **macOS** — double-click → Font Book → Install Font
- **Web** — use `web/手写楷.woff2` (15 MB) with `@font-face`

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
python3 build_hand.py    base.ttf bold.ttf 7.5 1.0 1.0 0.0   # bold, upright
python3 round_smooth.py  bold.ttf rounded.ttf 1           # round outlines
python3 finalize_A.py    rounded.ttf wenkai.ttf out.ttf    # fill codepoints + symbols
python3 fill_symbols.py out.ttf                          # reuse sibling glyphs for missing marks
python3 rename_A.py     out.ttf 手写楷.ttf               # naming + metric audit
```

## Engineering fixes included

| Issue | Fix |
|---|---|
| Bold fallback blew out counters (`口` showed a gap) | Retry union with decreasing stroke width (0.7d → 0.5d → 0.3d) |
| Symbol advances too narrow, arrows overlapped | `adv = max(old, ink width + 110)` on replacement |
| Format 4 cmap overflow on non-BMP code points | BMP-only format 4 + full format 12 |
| Broken `vmtx` table blocked every subsetting tool | Removed `vmtx` / `vhea` |
| `hmtx.lsb ≠ xMin` (horizontal drift in Word) | Recalculated `lsb = xMin` for all glyphs |
| Donor lacks ✔✘ outlines | Reuse sibling ✓✗ glyphs in cmap, no new glyphs added |

## License

- Base: MaokenYingBiKaiShuJ (猫啃网, based on 随峰体) — SIL OFL 1.1
- Fallback: LXGW WenKai / Klee One — SIL OFL 1.1
- This derivative is under **SIL Open Font License 1.1** (see `LICENSE.txt`). Free to use, modify, embed and redistribute — the font file itself may **not** be sold on its own, and copyright notices must be kept.

Online preview: <https://lxy-code-c.github.io/shouxie-kai/>
