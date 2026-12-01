# -*- coding: utf-8 -*-
"""
框架图（检索流程图）一键生成脚本 —— 仿 PRISMA 步骤式版式
  特点：先测量文字的真实渲染尺寸，再按文字裁框，四周留白严格一致，绝不出现“字顶出框”。
运行：D:\\Python314\\python.exe 框架图绘制代码.py
输出：框架图中文_新版.png（300 DPI，可直接插入 Word）
改内容：只改下面 STEPS / BOTTOM / TITLE 即可，框的大小全部自动适配。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# ================== 在这里改内容 ==================
TITLE = "图 1  文献检索与筛选流程"
STEPS = [
    ("步骤1\n初步检索",
     "数据库：Web of Science 核心合集\n"
     "检索时间：2022—2026 年\n"
     "检索式：TS=(\"brain-computer interface\" OR \"brain-machine interface\" OR BCI)",
     "原始题录\n1231 篇"),
    ("步骤2\n词项回溯清洗",
     "剔除缩写 BMI 误检文献（体质指数、商业模式创新等同名异义）\n"
     "共剔除 210 篇（占 17.1%）",
     "剩余\n1021 篇"),
    ("步骤3\n信号相关性筛查",
     "人工复核题录与摘要，剔除不含 BCI / 脑电信号记录的文献\n"
     "共剔除 6 篇",
     "剩余\n1015 篇"),
    ("步骤4\n纳入文献",
     "最终纳入文献\n（2022—2026 年，共 1015 篇）",
     "纳入\n1015 篇"),
]
BOTTOM = "文献计量分析（全领域 1015 篇；另设大模型专项子集 18 篇）"
OUT = "框架图中文_新版.png"

# ================== 版式参数（单位：英寸） ==================
PAD_X, PAD_Y   = 0.20, 0.13   # 框内四周留白（想更贴就调小）
COL_GAP        = 0.30         # 三列间距
ROW_GAP        = 0.42         # 行间距（箭头长度）
MARGIN         = 0.35         # 图四周留白
TITLE_SPACE    = 0.62         # 标题占位
FS_LEFT, FS_MID, FS_RIGHT, FS_BOT = 12.5, 10.5, 10.5, 11.5
LINE = {"left": 1.7, "mid": 1.9, "right": 1.7}   # 行距
RADIUS = 0.055                # 圆角半径
# ========================================================

def measure(texts, fs, lp, fig):
    """在临时图上测量多行文字的渲染尺寸，返回 (宽, 高)，单位：英寸"""
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    dpi = fig.dpi
    res = []
    for t in texts:
        obj = ax.text(0.5, 0.5, t, ha="center", va="center",
                      fontsize=fs, linespacing=lp)
        fig.canvas.draw()
        bb = obj.get_window_extent()
        res.append(((bb.x1 - bb.x0) / dpi, (bb.y1 - bb.y0) / dpi))
        obj.remove()
    fig.delaxes(ax)
    return res

# ---------- 第一遍：量文字 ----------
probe = plt.figure(figsize=(10, 8), dpi=100)
m_left  = measure([s[0] for s in STEPS], FS_LEFT,  LINE["left"],  probe)
m_mid   = measure([s[1] for s in STEPS], FS_MID,   LINE["mid"],   probe)
m_right = measure([s[2] for s in STEPS], FS_RIGHT, LINE["right"], probe)
m_bot   = measure([BOTTOM], FS_BOT, 1.4, probe)[0]
plt.close(probe)

# 列宽 = 该列最长文字 + 两侧留白；行高 = 该行最高文字 + 上下留白
LW = max(w for w, _ in m_left)  + 2 * PAD_X
MW = max(w for w, _ in m_mid)   + 2 * PAD_X
RW = max(w for w, _ in m_right) + 2 * PAD_X
BW = m_bot[0] + 2 * PAD_X
RH = [max(m_left[i][1], m_mid[i][1], m_right[i][1]) + 2 * PAD_Y
      for i in range(len(STEPS))]
BH = m_bot[1] + 2 * PAD_Y

W = max(MARGIN * 2 + LW + COL_GAP + MW + COL_GAP + RW, BW + 2 * MARGIN)
H = TITLE_SPACE + sum(RH) + ROW_GAP * len(STEPS) + BH + 2 * MARGIN

# ---------- 第二遍：按测量结果画图（坐标直接用英寸） ----------
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.set_xlim(0, W); ax.set_ylim(0, H)
ARROW, EDGE = "#404040", "#404040"

def box(x, y, w, h, fc, dashed=False, round=True):
    ls = (0, (5, 3)) if dashed else "-"
    if round:
        p = FancyBboxPatch((x, y), w, h,
                           boxstyle=f"round,pad=0,rounding_size={min(RADIUS, h / 2.2)}",
                           fc=fc, ec=EDGE, lw=1.2, ls=ls, mutation_aspect=1)
    else:
        p = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0",
                           fc=fc, ec=EDGE, lw=1.2, ls=ls)
    ax.add_patch(p)
    return (x, y, w, h)      # 返回框的真实几何（英寸坐标，= 数据坐标）

PAIRS = []   # (名称, 文字对象, 框的 (x,y,w,h))，用于最终自检

x_left  = MARGIN
x_mid   = x_left + LW + COL_GAP
x_right = x_mid + MW + COL_GAP
x_mid_c = x_mid + MW / 2

y = H - MARGIN - TITLE_SPACE
for i, (lab, mid, cnt) in enumerate(STEPS):
    h = RH[i]; bot_ = y - h
    bl = box(x_left, bot_, LW, h, "#D9D9D9")
    bm = box(x_mid,  bot_, MW, h, "white")
    rh = m_right[i][1] + 2 * PAD_Y
    br = box(x_right, bot_ + (h - rh) / 2, RW, rh, "white")
    tl = ax.text(x_left + LW / 2,  bot_ + h / 2, lab, ha="center", va="center",
                 fontsize=FS_LEFT,  fontweight="bold", linespacing=LINE["left"])
    tm = ax.text(x_mid + MW / 2,   bot_ + h / 2, mid, ha="center", va="center",
                 fontsize=FS_MID,   linespacing=LINE["mid"])
    tr = ax.text(x_right + RW / 2, bot_ + h / 2, cnt, ha="center", va="center",
                 fontsize=FS_RIGHT, linespacing=LINE["right"])
    PAIRS += [(f"步骤{i+1}左", tl, bl), (f"步骤{i+1}中", tm, bm), (f"步骤{i+1}右", tr, br)]
    if i < len(STEPS) - 1:
        ax.add_patch(FancyArrowPatch((x_mid_c, bot_), (x_mid_c, bot_ - ROW_GAP),
                                     arrowstyle="-|>", mutation_scale=18,
                                     lw=1.6, color=ARROW))
    y = bot_ - ROW_GAP

y_bot = y - BH
bb = box(W / 2 - BW / 2, y_bot, BW, BH, "white", dashed=True, round=False)
tb = ax.text(W / 2, y_bot + BH / 2, BOTTOM, ha="center", va="center",
             fontsize=FS_BOT, fontweight="bold")
PAIRS += [("底部框", tb, bb)]
ax.add_patch(FancyArrowPatch((x_mid_c, y), (x_mid_c, y_bot + BH),
                             arrowstyle="-|>", mutation_scale=18, lw=1.6, color=ARROW))

ax.set_title(TITLE, fontsize=15, fontweight="bold", pad=10)

# ---------- 真图自检：逐个比对「文字包围盒」与「框包围盒」 ----------
fig.canvas.draw()
rend = fig.canvas.get_renderer()
dpi = fig.dpi
ok = True
for name, txt, (bx, by, bw_, bh_) in PAIRS:
    tb = txt.get_window_extent(rend)                 # 文字 → 像素
    pb = ax.transData.transform([(bx, by), (bx + bw_, by + bh_)])   # 框 → 像素
    # 显示坐标 y 向上为正：pb[0]=左下, pb[1]=右上
    slack = [tb.x0 - pb[0][0],                       # 左：字左 − 框左
             pb[1][0] - tb.x1,                       # 右：框右 − 字右
             tb.y0 - pb[0][1],                       # 下：字下 − 框下
             pb[1][1] - tb.y1]                       # 上：框上 − 字上
    gap_min = min(slack) / dpi
    flag = "✓" if min(slack) > -0.5 else "✗"
    if min(slack) <= -0.5:
        ok = False
    mm = [s / dpi * 25.4 for s in slack]
    print(f"  {flag} {name:<8} 最小留白 {gap_min * 25.4:.1f} mm　"
          f"(左{mm[0]:.1f} 右{mm[1]:.1f} 下{mm[2]:.1f} 上{mm[3]:.1f})")
print("框内留白自检：", "全部通过，字全部被框住" if ok else "存在溢出，请缩短文字或调小字号")

fig.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
print(f"画布 {W:.2f} × {H:.2f} in　已生成：{OUT}")
