# -*- coding: utf-8 -*-
"""v4 样张：A4 手写楷（字幕行楷）、B3 毛笔楷，以及与视频参考帧的对照图。"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "/home/user/.doubao/agent_mode/workspace/.sessions/38457870620801026/agents/m_0cwGoMzaXdx"
DEL = "/home/user/Doubao/chats/38457870620801026/手写楷"
A = os.path.join(BASE, "v4/A4_final.ttf")
B = os.path.join(BASE, "v4/B3_final.ttf")
os.makedirs(os.path.join(DEL, "样张"), exist_ok=True)

BLACK = (30, 30, 30)
WHITE = (245, 245, 245)
GRAY = (140, 140, 140)


def render(font, lines, out, bg="#222", fg=WHITE, size=46, pad=30, lh=72):
    f = ImageFont.truetype(font, size)
    w = max(int(f.getlength(s)) for s in lines) + pad * 2
    h = lh * len(lines) + pad * 2
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    for i, s in enumerate(lines):
        d.text((pad, pad + i * lh), s, fill=fg, font=f)
    img.save(out)
    print("saved", out, img.size)


a_lines = [
    "被宋理宗亲自从第七名提拔成了状元",
    "可命运偏偏把他推到了悬崖边",
    "就是那首千古流传的《过零丁洋》：",
    "选择不同，但各有各的道理",
    "他守的是儒家的道统，是读书人的气节",
    "留一点火种，给麻木的世人做一个榜样",
    "0123456789，。？！：、“”《》（）①②③ ✓✗★☆",
]
b_lines = [
    "文天祥　留取丹心照汗青",
    "人生自古谁无死",
    "可命运偏偏把他推到了悬崖边",
    "就是那首千古流传的《过零丁洋》",
    "他守的是儒家的道统，是读书人的气节",
]

render(A, a_lines, os.path.join(DEL, "样张/手写楷_v4_样张.png"))
render(B, b_lines, os.path.join(DEL, "样张/毛笔楷_v1_样张.png"))

# 白底黑字版本（便于打印查看）
render(A, a_lines[:5], os.path.join(DEL, "样张/手写楷_白底样张.png"),
       bg="white", fg=BLACK)
render(B, b_lines[:4], os.path.join(DEL, "样张/毛笔楷_白底样张.png"),
       bg="white", fg=BLACK)

# 对照：视频字幕参考帧 vs A4
t_sub = Image.open(os.path.join(BASE, "df/a_sub.png"))
fa = ImageFont.truetype(A, 46)
canvas = Image.new("RGB", (2000, 200), "#222")
da = ImageDraw.Draw(canvas)
da.text((30, 70), "被宋理宗亲自从第七名提拔成了状元", fill=WHITE, font=fa)
comp = Image.new("RGB", (2000, t_sub.height + canvas.height), "#111")
comp.paste(t_sub, (0, 0))
comp.paste(canvas, (0, t_sub.height))
comp.save(os.path.join(DEL, "样张/对照_视频字幕vs手写楷.png"))

# 对照：视频标题参考帧 vs B3
t_title = Image.open(os.path.join(BASE, "df/a_title.png"))
fb = ImageFont.truetype(B, 64)
canvas2 = Image.new("RGB", (1200, 220), "#222")
db = ImageDraw.Draw(canvas2)
db.text((40, 70), "文天祥", fill=WHITE, font=fb)
t_title = t_title.resize((1200, int(t_title.height * 1200 / t_title.width)))
comp2 = Image.new("RGB", (1200, t_title.height + canvas2.height), "#111")
comp2.paste(t_title, (0, 0))
comp2.paste(canvas2, (0, t_title.height))
comp2.save(os.path.join(DEL, "样张/对照_视频标题vs毛笔楷.png"))
print("all samples done")
