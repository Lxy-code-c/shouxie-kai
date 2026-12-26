# -*- utf-8 -*-
"""用 A4_final 重出交付样张 PNG，写入交付目录 样张/。"""
import os
from PIL import Image, ImageDraw, ImageFont

# 默认就是脚本所在的仓库根；换机器时不必改代码
BASE = os.environ.get("SHOUXIE_BASE") or os.path.dirname(os.path.abspath(__file__))
F = os.path.join(BASE, "手写楷.ttf")
OUT = os.path.join(BASE, "样张")
os.makedirs(OUT, exist_ok=True)  # 新克隆的仓库里没有这个目录，别让脚本一跑就崩
RED = (214, 8, 36); BLACK = (25, 25, 25); LG = (150, 150, 150)
DEJA = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

# 1 批注样张
items = [{"text": "常用评析模式", "size": 92, "gap": 20},
         {"text": "这句话运用打比方的说明方法，把……比作……，", "size": 76},
         {"text": "生动形象地写出了事物……的特点，使说明", "size": 76},
         {"text": "更形象、更有趣。", "size": 76},
         {"text": "答题模板：①点明手法 ②结合内容 ③说明效果", "size": 64, "gap": 48},
         {"text": "比喻、拟人、夸张、排比、反问、设问、对偶", "size": 64}]
W = 2100
H = int(128) + sum(int(it.get("gap", 16) + it["size"] * 1.55) for it in items)
img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
y = 32
for it in items:
    y += it.get("gap", 16)
    d.text((64, y), it["text"], fill=RED, font=ImageFont.truetype(F, it["size"]))
    y += it["size"] * 1.55
img.save(os.path.join(OUT, "批注样张.png"))

# 2 作文批注
W = 2000
img = Image.new("RGB", (W, 1250), "white"); d = ImageDraw.Draw(img)
body = ImageFont.truetype(F, 58); note = ImageFont.truetype(F, 46)
lab = ImageFont.truetype(DEJA, 26)
y = 50
d.text((70, y), "那一刻，我长大了", fill=BLACK, font=ImageFont.truetype(F, 80)); y += 140
for ln in ["  那天下午，雨下得很大。我站在校门口，望着屋檐下",
           "  连成线往下淌的雨水，心里像被谁攥住了一样。外婆",
           "  还没有来。同学们一个个被接走，只剩下我一个人。"]:
    d.text((70, y), ln, fill=BLACK, font=body); y += 96
d.text((1160, y - 330), "“攥住”一词用得妙，把焦急写活了。", fill=RED, font=note)
d.text((1160, y - 250), "建议此处加一句环境描写，烘托心情。", fill=RED, font=note)
for ln in ["  终于，一把旧雨伞出现在雨幕尽头。她走得很慢，鞋",
           "  子全湿了，裤脚上沾满泥点。她把伞往我这边倾斜，",
           "  自己半边肩膀露在雨里。"]:
    d.text((70, y), ln, fill=BLACK, font=body); y += 96
d.text((1160, y - 190), "细节好！倾斜的伞=爱的倾斜，可再点一句。", fill=RED, font=note)
d.text((70, y + 20), "  那一刻我忽然明白：长大，是学会替别人撑伞。", fill=BLACK, font=body)
d.text((70, y + 140), "——六年级作文片断 · 手写楷批注示范", fill=LG, font=lab)
img.save(os.path.join(OUT, "作文批注样张.png"))

# 3 符号总览
rows = [("标点", "；，。？！：、“”‘’……——《》【】（）"),
        ("圈码", "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㈠㈡㈢Ⅰ Ⅱ Ⅲ"),
        ("数学", "＋－×÷±≈≤≥≠∞∑∮√∫∕％‰‱℃"),
        ("箭头图形", "←↑→↓↔⇒⇔★☆○●◇◆□■△▲※"),
        ("其他符号", "✓✔✗✘™©®℡°§¶†‡•·№")]
img = Image.new("RGB", (2100, 110 * len(rows) + 60), "white"); d = ImageDraw.Draw(img)
y = 30
for t, s in rows:
    d.text((30, y + 14), t, fill=LG, font=ImageFont.truetype(DEJA, 24))
    d.text((200, y), s, fill=RED, font=ImageFont.truetype(F, 62)); y += 110
img.save(os.path.join(OUT, "符号总览.png"))

# 4 多字号
size_rows = [(22, "五号 10.5pt"), (26, "小四 12pt"), (35, "三号 16pt"), (48, "二号 22pt")]
img = Image.new("RGB", (2000, 150 * len(size_rows) + 60), "white"); d = ImageDraw.Draw(img)
sample = "这句话运用打比方的说明方法，生动形象地写出了特点。"
y = 30
for sz, label in size_rows:
    d.text((60, y + 10), label, fill=LG, font=ImageFont.truetype(DEJA, 24))
    d.text((360, y), sample, fill=BLACK, font=ImageFont.truetype(F, sz)); y += 150
img.save(os.path.join(OUT, "多字号样张.png"))

print("samples ok ->", OUT)
