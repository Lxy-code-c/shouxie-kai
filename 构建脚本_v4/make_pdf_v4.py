# -*- coding: utf-8 -*-
"""v4 两款字体成品样张 PDF：手写楷（字幕行楷）、毛笔楷。"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "/home/user/.doubao/agent_mode/workspace/.sessions/38457870620801026/agents/m_0cwGoMzaXdx"
DEL = "/home/user/Doubao/chats/38457870620801026/手写楷"
RED = (214, 8, 36)
BLACK = (30, 30, 30)
GRAY = (140, 140, 140)
LINE = (232, 229, 223)
W, H = 1240, 1754
M = 90


def wrap(text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if font.getlength(cur + ch) <= maxw:
            cur += ch
        else:
            lines.append(cur); cur = ch
    if cur:
        lines.append(cur)
    return [x for x in lines if x]


def make_pdf(font_path, title, sub, sentences, out, note_lines):
    f0 = ImageFont.truetype(font_path, 34)
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    y = 80
    d.text((M, y), title, fill=GRAY, font=ImageFont.truetype(
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 22))
    y += 60
    d.text((M, y), sub, fill=RED, font=ImageFont.truetype(
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 40))
    y += 110
    for s in sentences:
        for ln in wrap(s, f0, W - 2 * M):
            d.text((M, y), ln, fill=BLACK, font=f0)
            y += 58
        y += 18
    y += 20
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 40
    d.text((M, y), "符号对照", fill=RED, font=ImageFont.truetype(
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 32))
    y += 70
    sym_f = ImageFont.truetype(font_path, 30)
    for tag, s in note_lines:
        d.text((M, y + 10), tag, fill=GRAY, font=ImageFont.truetype(
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 20))
        for ln in wrap(s, sym_f, W - M - 200):
            d.text((M + 190, y), ln, fill=BLACK, font=sym_f)
            y += 48
        y += 26
    d.line([(M, H - 80), (W - M, H - 80)], fill=LINE, width=2)
    d.text((M, H - 60), title, fill=GRAY, font=ImageFont.truetype(
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 20))
    img.save(out, resolution=150.0)
    print("saved", out, round(os.path.getsize(out) / 1024, 1), "KB")


sym_rows = [
    ("标点", "；，。？！：、“”‘’……——《》【】（）"),
    ("圈码", "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳ Ⅰ Ⅱ Ⅲ"),
    ("数学", "＋－×÷±≈≤≥≠∞∑√％‰℃"),
    ("图形", "←↑→↓↔ ★☆○●◇◆□■△▲※"),
    ("其他", "✓✔✗✘ ™©®℡ °§¶†‡•·№"),
]

make_pdf(
    os.path.join(DEL, "手写楷.ttf"),
    "手写楷 v4.000 · 字幕行楷 · 43,508 字符 · SIL OFL 1.1",
    "旁白字幕款手写楷",
    [
        "被宋理宗亲自从第七名提拔成了状元。",
        "可命运偏偏把他推到了悬崖边。",
        "就是那首千古流传的《过零丁洋》：",
        "选择不同，但各有各的道理。",
        "他守的是儒家的道统，是读书人的气节。",
        "留一点火种，给麻木的世人做一个榜样。",
    ],
    os.path.join(DEL, "手写楷_成品样张.pdf"),
    sym_rows,
)

make_pdf(
    os.path.join(DEL, "毛笔楷.ttf"),
    "毛笔楷 v1.000 · 标题大字 · 43,495 字符 · SIL OFL 1.1",
    "毛笔书法楷（标题/封面用）",
    [
        "文天祥　留取丹心照汗青",
        "人生自古谁无死",
        "可命运偏偏把他推到了悬崖边",
        "就是那首千古流传的《过零丁洋》",
        "他守的是儒家的道统，是读书人的气节",
    ],
    os.path.join(DEL, "毛笔楷_成品样张.pdf"),
    sym_rows,
)
