# Shouxie Kai · Maobi Kai 手写楷 / 毛笔楷

Two Chinese Kai typefaces rebuilt from the calligraphic features of a reference video (narration subtitles + brush title):

- **Shouxie Kai 手写楷 v4.100** — a running-script Kai for subtitles / body text: ~6° right slant, sharp flared strokes, occasional cursive links; outlines are **not** rounded wholesale. **v4.100 raises the stroke weight to match the reference subtitles (ink coverage 18.9% → 23.5%) and scales the face up by 3%**, still crisp at small sizes.
- **Maobi Kai 毛笔楷 v1.000** — a heavy brush Kai for covers / headlines: slanted horizontals, thick uprights, broad opening sweeps, kept dry-brush texture and rough ends, squared and upright.

**中文** → [README.md](README.md)　|　**Live preview** → <https://lxy-code-c.github.io/shouxie-kai/>

![Shouxie sample](样张/手写楷_v41_样张.png)
![Maobi sample](样张/毛笔楷_v1_样张.png)

## Overview

| Item | Shouxie Kai | Maobi Kai |
|---|---|---|
| Use case | Subtitles, body, annotations | Covers, headlines, large slogans |
| Skeleton | MaokenYingBiKaiShuJ (SIL OFL 1.1) | MaShanZheng-Regular (SIL OFL 1.1) |
| Fill source | LXGW WenKai (SIL OFL 1.1) | XuandongKaishu (SIL OFL 1.1) + LXGW WenKai |
| Characters | **43,508** | **43,495** |
| Glyphs | 47,326 | 47,265 |
| TTF size | ~30 MB | ~30 MB |
| Web woff2 | `web/手写楷.woff2` (12.0 MB) | `web/毛笔楷.woff2` (9.7 MB) |
| Version | 4.100 | 1.000 |
| Internal name | `Shouxie Kai / ShouxieKai-Regular` | `Maobi Kai / MaobiKai-Regular` |

## Shouxie Kai v4 features

| Dimension | Approach |
|---|---|
| Weight | pathops stroke union, +7.5/1000 em (true outline emboldening, not faux bold); thinner horizontals, slightly heavier verticals |
| Slant | ~6° right slant (sh=0.06); xs=1.03, ys=0.98 |
| Terminals | Sharp flared撇捺 and pointy-square ends; the old wholesale Chaikin rounding is skipped |
| Skeleton | Pen-Kai base with local cursive links; relaxed center, open sweeps |
| Punctuation / symbols | Native Kai punctuation; circled numerals, arrows, ✓✗, ™©®℡ and more unified; missing outlines reuse sibling glyphs |
| Coverage | Common CJK covered; rare characters fall back to LXGW WenKai (print-Kai style, expected difference) |

## Maobi Kai v1 features

| Dimension | Approach |
|---|---|
| Weight | Light stroke union d=4.0/1000 em on the MaShanZheng skeleton, keeping brush heaviness |
| Shape | Upright (sh=0); slanted horizontals, thick uprights, broad sweeps, squared edges |
| Dry brush | Kept brush streaks, rough ends and dry-brush texture; not smoothed flat |
| Fill | XuandongKaishu first, then LXGW WenKai; symbols completed to the same spec as Shouxie Kai |

## Install

- **Windows** — right-click `手写楷.ttf` / `毛笔楷.ttf` → Install → restart Word / WPS → search "手写楷" / "毛笔楷"
- **macOS** — double-click → Font Book → Install Font
- **Web** — use `web/手写楷.woff2` / `web/毛笔楷.woff2` with `@font-face`

## Recommended typography

| Setting | Shouxie Kai | Maobi Kai |
|---|---|---|
| Size | 10.5 pt body / 9 pt annotation | Headline only, not body text |
| Line height | 1.4 | 1.2–1.3 |
| Bold | Off — one emboldening pass already included | Off — the brush is already heavy |
| Body color | `#1E1E1E`, annotation `rgb(214, 8, 36)` | Per cover design |

## Samples

| Image | Note |
|---|---|
| [Subtitle vs Shouxie](样张/对照_视频字幕vs手写楷.png) | Reference subtitle frame vs Shouxie v4 render |
| [Title vs Maobi](样张/对照_视频标题vs毛笔楷.png) | Reference title frame vs Maobi v1 render |
| [Shouxie white-bg](样张/手写楷_白底样张.png) | Body text sample on white |
| [Maobi white-bg](样张/毛笔楷_白底样张.png) | Large brush sample on white |

Open `字体预览.html` next to the ttf files for a browser preview.

## Rebuild from source

Scripts are in `构建脚本_v4/`:

```bash
# Shouxie Kai: bold → slant → fill codepoints/symbols → naming audit
python3 构建脚本_v4/build_hand.py   maoken.ttf bold.ttf 7.5 1.03 0.98 0.06
python3 构建脚本_v4/finalize_A.py   bold.ttf wenkai.ttf out.ttf
python3 构建脚本_v4/fill_symbols.py out.ttf
python3 构建脚本_v4/rename_v4.py    out.ttf 手写楷.ttf ...

# Maobi Kai: light stroke on MaShanZheng → fill → symbols → naming audit
python3 构建脚本_v4/build_hand.py   mashan.ttf bold.ttf 4.0 1.0 1.0 0.0
python3 构建脚本_v4/finalize_A.py   bold.ttf fallback.ttf out.ttf
python3 构建脚本_v4/fill_symbols.py out.ttf
python3 构建脚本_v4/rename_v4.py    out.ttf 毛笔楷.ttf ...

# QA: missing codepoints / composites / empty glyphs / extrema / symbols
python3 构建脚本_v4/qa_A.py out.ttf
# Sample images / PDFs
python3 构建脚本_v4/make_samples_v4.py
python3 构建脚本_v4/make_pdf_v4.py
```

## Honest boundaries

- The reference video is only 640×360, compressed and outlined; the original font name cannot be locked to 100%. This repo derives observable outline features from open-source bases; it does not copy the original font files.
- Outline transformations cannot synthesize per-character cursive links from scratch; rare-character fallback to WenKai is print-Kai by design.
- The old v3.5 "neat, rounded, wholesale-corner-rounding" direction was rejected by the target shapes; legacy scripts are archived in `构建脚本_v3/`.

## License

- Base: MaokenYingBiKaiShuJ (猫啃网, based on 随峰体) — SIL OFL 1.1
- Base: MaShanZheng-Regular (googlefonts/mashanzheng) — SIL OFL 1.1
- Fallback: LXGW WenKai / XuandongKaishu — SIL OFL 1.1
- This derivative is under **SIL Open Font License 1.1** (see `LICENSE.txt`). Free to use, modify, embed and redistribute — the font file itself may **not** be sold on its own, and copyright notices must be kept.
