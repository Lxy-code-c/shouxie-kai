# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os

# 目录通过环境变量或命令行覆盖，默认就是脚本自己所在的仓库根：
# 硬编码某台机器上的绝对路径既不可移植，也把本机目录结构写进了公开仓库。
BASE = os.environ.get("SHOUXIE_BASE") or os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(BASE, "output/A4_final.ttf")
if not os.path.exists(FONT):
    raise SystemExit("缺字体文件 %s：请先用 finalize_A.py 生成，或用 SHOUXIE_BASE 指向含有 output/A4_final.ttf 的目录" % FONT)
RED = (214, 8, 36)
BLACK = (30, 30, 30)
GRAY = (140, 140, 140)
LINE = (232, 229, 223)
W, H = 1240, 1754
M = 90


def fnt(size):
    return ImageFont.truetype(FONT, size)


PUNCT = "，。！？、；：”》）…—"

def wrap(text, font, maxw, avoid=False):
    lines, cur = [], ""
    for ch in text:
        if font.getlength(cur + ch) <= maxw:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    if avoid:
        for i in range(1, len(lines)):
            if lines[i][:1] in PUNCT:
                lines[i - 1] += lines[i][0]
                lines[i] = lines[i][1:]
    return [ln for ln in lines if ln]


def page():
    img = Image.new("RGB", (W, H), "white")
    return img, ImageDraw.Draw(img)


def footer(d, page_no, total):
    d.line([(M, H - 80), (W - M, H - 80)], fill=LINE, width=2)
    d.text((M, H - 60), "手写楷 3.500 · 43,506 字符 · SIL OFL 1.1", fill=GRAY,
           font=fnt(20))
    d.text((W - M - 120, H - 60), f"第 {page_no} 页 / 共 {total} 页", fill=GRAY,
           font=fnt(20))


# ---------------- 第 1 页：正文 + 批注 ----------------
img, d = page()
y = 80
d.text((M, y), "手写楷 3.500 · 成品样张", fill=GRAY,
       font=fnt(22))
y += 60
d.text((M, y), "批注示例", fill=RED, font=fnt(64))
y += 120

body1 = ("那天下午，雨下得很大。我站在校门口，望着屋檐下连成线往下淌的雨水，"
         "心里像被谁攥住了一样。外婆还没有来，同学们一个个被接走，只剩下我一个人。")
note1 = "批注：“攥住”一词用得妙，把焦急写活了，建议此处加一句环境描写烘托心情。"

body2 = ("终于，一把旧雨伞出现在雨幕尽头。她走得很慢，鞋子全湿了，裤脚上沾满泥点。"
         "她把伞往我这边倾斜，自己半边肩膀露在雨里。")
note2 = "批注：细节好！倾斜的伞＝爱的倾斜，可以再点一句当时的心情。"

body3 = "那一刻，我忽然明白：长大，是学会替别人撑伞。"
note3 = "批注：结尾由事及理，点题自然，是全文的升华句。"

body_f = fnt(34)
note_f = fnt(28)
for body, note in [(body1, note1), (body2, note2), (body3, note3)]:
    for ln in wrap(body, body_f, W - 2 * M, avoid=True):
        d.text((M, y), ln, fill=BLACK, font=body_f)
        y += 58
    y += 12
    for ln in wrap(note, note_f, W - 2 * M - 30, avoid=True):
        d.text((M + 30, y), ln, fill=RED, font=note_f)
        y += 46
    y += 34

y += 10
d.line([(M, y), (W - M, y)], fill=LINE, width=2)
y += 40
d.text((M, y), "说明方法批注", fill=RED, font=fnt(40))
y += 70
red_f = fnt(32)
red_lines = [
    "这句话运用打比方的说明方法，把……比作……，",
    "生动形象地写出了事物……的特点，使说明更形象、更有趣。",
    "答题要点：①点明手法　②结合内容　③说明效果。",
]
for ln in red_lines:
    d.text((M, y), ln, fill=RED, font=red_f)
    y += 56

footer(d, 1, 2)
pages = [img]

# ---------------- 第 2 页：符号 + 字号对照 ----------------
img, d = page()
y = 80
d.text((M, y), "符号与字号对照", fill=RED, font=fnt(56))
y += 110

rows = [
    ("标点", "；，。？！：、“”‘’……——《》【】（）"),
    ("圈码", "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳ ㈠㈡㈢ Ⅰ Ⅱ Ⅲ"),
    ("数学", "＋－×÷±≈≤≥≠∞∑∮√∫∕％‰‱℃"),
    ("图形箭头", "←↑→↓↔⇒⇔ ★☆○●◇◆□■△▲※"),
    ("其他", "✓✔✗✘ ™©®℡ °§¶†‡•·№"),
]
lab_f = fnt(22)
sym_f = fnt(30)
for tag, s in rows:
    d.text((M, y + 10), tag, fill=GRAY, font=lab_f)
    for ln in wrap(s, sym_f, W - M - 200):
        d.text((M + 190, y), ln, fill=RED, font=sym_f)
        y += 48
    y += 26

y += 10
d.line([(M, y), (W - M, y)], fill=LINE, width=2)
y += 40
d.text((M, y), "字号对照", fill=RED, font=fnt(40))
y += 70
size_rows = [(22, "五号 10.5pt"), (26, "小四 12pt"), (35, "三号 16pt"), (48, "二号 22pt")]
for sz, label in size_rows:
    d.text((M, y), label, fill=GRAY, font=lab_f)
    sample = "这句话运用打比方的说明方法，生动形象地写出了特点。"
    sf = fnt(sz)
    first = True
    for ln in wrap(sample, sf, W - M - 260, avoid=True):
        d.text((M + 260, y - (6 if first else 0)), ln, fill=BLACK, font=sf)
        y += sz + 10
        first = False
    y += 32 - sz

y += 20
d.line([(M, y), (W - M, y)], fill=LINE, width=2)
y += 40
d.text((M, y), "数字 · 英文 · 混排", fill=RED, font=fnt(40))
y += 70
mix = fnt(32)
for ln in ["0123456789　ABCDEFGHIJKLMNOPQRSTUVWXYZ",
           "abcdefghijklmnopqrstuvwxyz",
           "第 1 题：3.14 × 2 ≈ 6.28，面积＝πr²。"]:
    d.text((M, y), ln, fill=BLACK, font=mix)
    y += 56

footer(d, 2, 2)
pages.append(img)

out = os.path.join(BASE, "手写楷_成品样张.pdf")
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150.0)
print("saved", out, round(os.path.getsize(out) / 1024, 1), "KB")
