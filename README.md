# 手写楷 · Shouxie Kai

一套端正、圆润的中文楷体字库：中性笔质感，笔画端头和转角收圆，整字扶正不斜，标点是楷体原生形，符号齐整。

**English** → [README_EN.md](README_EN.md)　|　**在线预览** → <https://lxy-code-c.github.io/shouxie-kai/>

![批注样张](样张/批注样张.png)

## 特点

| 项目 | 说明 |
|---|---|
| 骨架 | 猫啃硬笔楷书 MaokenYingBiKaiShuJ（SIL OFL 1.1），中性笔硬笔手写，无毛笔顿角 |
| 圆润化 | 轮廓重采样 → Chaikin 角切削（u=0.36）→ Catmull-Rom 重构 → 二次曲线拟合，硬直角全部磨圆 |
| 笔重 | pathops 描边并集，整字外扩 7.5/1000 em（真路径加粗，非描影伪粗） |
| 字面 | 扶正不倾斜，纵向不拉伸 |
| 标点 | 逗号、句号、分号、顿号、引号、省略号、破折号全部楷体原生形 |
| 符号 | 圈码 ①–⑳、㈠–㈢、罗马数字、数学、箭头、几何图形、✓✗、™©®℡、°§¶†‡ 等 186 个统一楷体化 |
| 覆盖 | **43,508 字符**，CJK 基本区常用字全覆盖，生僻字由霞鹜文楷补位 |
| 文件 | 约 51 MB · 47,326 字形 · Version 3.500 · 内部名 `Shouxie Kai / 手写楷` |

## 安装

- **Windows**：右键 `手写楷.ttf` → 安装（或"为所有用户安装"）→ 重启 Word / WPS → 字体搜「手写楷」
- **macOS**：双击 → 字体册 → 安装字体
- **网页**：用 `web/手写楷.woff2`（15 MB）配 `@font-face`，免安装

## 排版参数

| 项目 | 值 |
|---|---|
| 字号 | 五号 10.5pt（正文）/ 小五 9pt（批注） |
| 行距 | 1.4 倍 |
| 批注色 | `rgb(214, 8, 36)` |
| 正文色 | `#1E1E1E` |
| 加粗 | 关闭，字形已含一层加粗 |

## 样张

![作文批注](样张/作文批注样张.png)
![符号总览](样张/符号总览.png)
![多字号](样张/多字号样张.png)

浏览器直接预览：打开 `字体预览.html`（与 `手写楷.ttf` 同目录）。

## 从源码构建（完全可复现）

```bash
python3 build_hand.py    基础.ttf 加粗.ttf 7.5 1.0 1.0 0.0   # 加粗、扶正
python3 round_smooth.py  加粗.ttf 磨圆.ttf 1               # 整圈磨圆
python3 finalize_A.py    磨圆.ttf 文楷加粗.ttf 成品.ttf      # 补码位 + 符号
python3 fill_symbols.py  成品.ttf                          # 缺码位复用同族轮廓
python3 rename_A.py       成品.ttf 手写楷.ttf               # 命名 + 度量体检
```

调参：`round_smooth.py` 的 `U`（0.36 → 0.42 更圆，0.28 更方）；`build_hand.py` 的加粗量（7.5 → 5～6 更细）。

## 已修的工程问题

| 问题 | 处理 |
|---|---|
| 加粗兜底把复合字腔撑破（如「口」出现缺口） | 改为逐级降低加粗量（0.7d → 0.5d → 0.3d）重试并集 |
| 符号步进没跟上字面宽度，箭头粘连 | 替换符号时 `adv = max(原步进, 字面宽 + 110)` |
| format 4 cmap 写入超 BMP 码位导致溢出 | format 4 只写 BMP，format 12 承载全量 |
| `vmtx` 表长度损坏，所有子集化工具报错 | 移除 `vmtx` / `vhea` |
| `hmtx.lsb` 与 `xMin` 不符，Word 中横向错位 | 全量重算 `lsb = xMin` |
| 供体缺 ✔✘ 轮廓 | cmap 复用同族 ✓✗ 字形，不新增字形 |

## 授权

- 基底：MaokenYingBiKaiShuJ（猫啃网，基于随峰体）— SIL OFL 1.1
- 补字：霞鹜文楷 LXGW WenKai / Klee One — SIL OFL 1.1
- 本衍生字体遵循 **SIL Open Font License 1.1**，见 `LICENSE.txt`：可自由使用、修改、嵌入、再分发；**不得单独售卖字体文件**，须保留版权声明与许可证。
