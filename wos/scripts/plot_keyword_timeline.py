# -*- coding: utf-8 -*-
"""
CiteSpace 风格「关键词共现时间线图（Timeline View）」——按本论文 1015 篇数据绘制
  · 口径：KeyWords Plus（ID 字段，归一化），总频次 ≥8 的词参与聚类
  · 聚类：Klausenberger 贪心模块度（resolution=2.5），仅保留 ≥3 词的聚类
  · 节点：x=词首现年份，大小∝频次，颜色=年份色；紫色外圈=中介中心性 ≥0.1
  · 弧线：共现 ≥4 次的关键词对（只画最强的 350 条防杂乱）
运行：D:\\Python314\\python.exe 关键词时间线图绘制代码.py
输出：关键词时间线图.png（300 DPI）
"""
import sys, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\脑机接口论文\.tmp")
from figlib import load, norm_kw
from collections import Counter, defaultdict
import numpy as np
import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib.path import Path
import matplotlib.patches as mpatches

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# ================== 可调参数 ==================
MIN_TOT   = 8      # 参与聚类的最低总频次
MIN_EDGE  = 4      # 画弧线的最低共现次数
RESOLUTION = 2.5   # 聚类分辨率（越大聚类越多）
MAX_CLUSTERS = 11  # 最多展示的聚类条数
MAX_EDGES = 350    # 最多画的弧线数
YEARS  = [2022, 2023, 2024, 2025, 2026]
YCOLOR = {2022: "#E31A1C", 2023: "#F28E2B", 2024: "#59A14F",
          2025: "#4E79A7", 2026: "#B07AA1"}
OUT = "关键词时间线图.png"
# ==============================================

# ---------- 1. 数据 ----------
rows, keep = load()
cnt, firsty, cooc = Counter(), {}, Counter()
for x in keep:
    ks, seen = [], set()
    for k in (x.get("ID", "") or "").split(";"):
        if not k.strip(): continue
        n = norm_kw(k)
        if n in seen: continue
        seen.add(n); ks.append(n)
        cnt[n] += 1
        py = x.get("PY", "")
        if py.isdigit(): firsty[n] = min(firsty.get(n, 9999), int(py))
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)): cooc[(ks[i], ks[j])] += 1

FIX = {"Eeg": "EEG", "Bci": "BCI", "Ai": "AI", "Ssvep": "SSVEP", "Erp": "ERP",
       "Cnn": "CNN", "Emg": "EMG", "Fmri": "fMRI", "Hci": "HCI", "Lstm": "LSTM",
       "Api": "API", "Tfr": "TFR", "Csp": "CSP", "Ict": "ICT"}
def disp(k):
    d = k.replace("-", " ").lower()
    return " ".join(FIX.get(w.capitalize(), w) for w in d.split())

nodes = [k for k, v in cnt.items() if v >= MIN_TOT]
G = nx.Graph(); G.add_nodes_from(nodes)
for (a, b), w in cooc.items():
    if a in G and b in G and w >= MIN_EDGE: G.add_edge(a, b, weight=w)

coms = sorted(greedy_modularity_communities(G, weight="weight", resolution=RESOLUTION),
              key=len, reverse=True)
coms = [c for c in coms if len(c) >= 3][:MAX_CLUSTERS]
kept = set().union(*coms)
print(f"词 {len(nodes)} / 展示聚类 {len(coms)} 个 / 展示节点 {len(kept)} 个")
for i, c in enumerate(coms):
    top = max(c, key=lambda k: cnt[k])
    print(f"  #{i}（{len(c)}词，代表：{disp(top)}）：", ", ".join(disp(k) for k in
          sorted(c, key=lambda k: -cnt[k])[:8]))

bet = nx.betweenness_centrality(G.subgraph(kept).copy(), weight=None)

# ---------- 2. 布局（英寸坐标） ----------
LANE_H   = 0.46
M_LEFT, M_RIGHT, M_TOP, M_BOT = 0.75, 2.05, 0.42, 0.95
TL_SPAN = 9.2                                 # 时间轴总宽（英寸）
x_of = {y: M_LEFT + TL_SPAN * i / (len(YEARS) - 1) for i, y in enumerate(YEARS)}
H = M_TOP + len(coms) * LANE_H + M_BOT
W = x_of[YEARS[-1]] + M_RIGHT

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.set_xlim(0, W); ax.set_ylim(0, H)
y_top = H - M_TOP

CLRCYC = ["#E31A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7F00", "#A65628",
          "#F781BF", "#159090", "#B8B800", "#6A3D9A", "#666666"]
cluster_color = {i: CLRCYC[i % len(CLRCYC)] for i in range(len(coms))}
cid = {}
lane_y = {}
for i, c in enumerate(coms):
    lane_y[i] = y_top - (i + 0.5) * LANE_H
    for k in c: cid[k] = i

# 聚类横线
for i in range(len(coms)):
    ax.plot([x_of[YEARS[0]], x_of[YEARS[-1]]], [lane_y[i]] * 2,
            color=cluster_color[i], lw=1.0, alpha=0.55, zorder=2)

# ---------- 3. 节点位置（同年同簇按半径顺次排开，保证不重叠） ----------
fmax = max(cnt[k] for k in kept)
def rad(k): return 0.030 + 0.115 * math.sqrt(cnt[k] / fmax)
groups = defaultdict(list)
for k in kept: groups[(cid[k], firsty[k])].append(k)
pos = {}
for (c, y0), g in groups.items():
    g.sort(key=lambda k: -cnt[k])
    px, pr_ = x_of[y0], 0.0
    for j, k in enumerate(g):
        r = rad(k)
        x = px + pr_ + r + 0.05 if j > 0 else px
        y = lane_y[c] - 0.085 * j
        pos[k] = (x, y)
        px, pr_ = x, r

# ---------- 4. 弧线（最强的 MAX_EDGES 条） ----------
edges = [(a, b, w) for (a, b), w in cooc.items()
         if a in kept and b in kept and w >= MIN_EDGE]
edges.sort(key=lambda e: -e[2]); edges = edges[:MAX_EDGES]
wmax = max(w for _, _, w in edges)
for a, b, w in edges:
    (x1, y1), (x2, y2) = pos[a], pos[b]
    if x1 > x2: (x1, y1), (x2, y2) = (x2, y2), (x1, y1)
    mx, my = (x1 + x2) / 2, max(y1, y2) + min(0.5, 0.10 * abs(x2 - x1) + 0.08)
    path = Path([(x1, y1), (mx, my), (x2, y2)], [Path.MOVETO, Path.CURVE3, Path.CURVE3])
    cc = cluster_color[cid[a]]
    ax.add_patch(mpatches.PathPatch(path, fill=False, edgecolor=cc,
                 lw=0.4 + 0.9 * (w / wmax), alpha=0.16 + 0.14 * (w / wmax), zorder=1))

# ---------- 5. 节点 ----------
fmax = max(cnt[k] for k in kept)
for k in kept:
    x, y = pos[k]; r = 0.030 + 0.115 * math.sqrt(cnt[k] / fmax)
    ax.add_patch(Circle((x, y), r, fc=YCOLOR[firsty[k]], ec="white", lw=0.5, zorder=3))
    if bet.get(k, 0) >= 0.1:
        ax.add_patch(Circle((x, y), r + 0.022, fill=False, ec="#7B2FF2", lw=2.0, zorder=3))

# ---------- 6. 标签（带碰撞避让） ----------
FS = 7.6
def lw_(s): return len(s) * FS * 0.55 / 72 + 0.03
placed = []
def fits(x0, x1, y0, y1):
    for px0, px1, py0, py1 in placed:
        if not (x1 < px0 or x0 > px1 or y1 < py0 or y0 > py1): return False
    return True
n_far = 0
for k in sorted(kept, key=lambda k: (-cnt[k], k)):
    x, y = pos[k]; r = 0.030 + 0.115 * math.sqrt(cnt[k] / fmax)
    d = disp(k); w_ = lw_(d)
    cands = []
    for dy in (r + 0.035, r + 0.035 + 0.115, r + 0.035 + 0.23,
               -(r + 0.105), -(r + 0.105) - 0.115, -(r + 0.105) - 0.23):
        cands += [(x, y + dy, "center"), (x + 0.10, y + dy, "left"),
                  (x - 0.10, y + dy, "right")]
    cands += [(x + r + 0.03, y, "left"), (x - r - 0.03, y, "right")]
    best = None; done = False
    for cx, cy, ha in cands:
        x0 = cx - w_ / 2 if ha == "center" else (cx if ha == "left" else cx - w_)
        x1 = x0 + w_
        if fits(x0, x1, cy - 0.052, cy + 0.052):
            placed.append((x0, x1, cy - 0.052, cy + 0.052))
            dist = abs(cy - y)
            ax.text(cx, cy, d, ha=ha, va="center", fontsize=FS, color="#111", zorder=4)
            if dist > 0.16:          # 放远了就画一条引导细线
                ax.plot([x, (x0 + x1) / 2], [y, cy], color="#B0B6BC", lw=0.45,
                        alpha=0.6, zorder=2)
                n_far += 1
            done = True; break
    if not done:
        ax.text(x, y + r + 0.035, d, ha="center", va="center", fontsize=FS,
                color="#111", zorder=4)
        placed.append((x - w_ / 2, x + w_ / 2, y + r, y + r + 0.10))
print(f"标签避让完成：引导线 {n_far} 条")

# ---------- 7. 右侧聚类标签 / 顶部年份 / 图例 ----------
for i, c in enumerate(coms):
    top = max(c, key=lambda k: cnt[k])
    ax.text(x_of[YEARS[-1]] + 0.18, lane_y[i], f"#{i} {disp(top)}",
            ha="left", va="center", fontsize=9.5, fontweight="bold",
            color=cluster_color[i], zorder=4)
for y in YEARS:
    ax.text(x_of[y], y_top + 0.13, str(y), ha="center", va="center",
            fontsize=9, color=YCOLOR[y], fontweight="bold")
# 左下年份图例（CiteSpace 风格）
for i, y in enumerate(YEARS):
    ax.text(0.28, y_top - len(coms) * LANE_H + 0.30 - i * 0.155,
            str(y), ha="left", va="center", fontsize=8.5,
            color=YCOLOR[y], fontweight="bold")

ax.text(W / 2, 0.16,
        f"图 X　关键词共现时间线图（KeyWords Plus 口径，2022—2026；"
        f"节点大小=频次，颜色=首现年份，紫色外圈=中介中心性≥0.1）",
        ha="center", va="center", fontsize=9.5, color="#333")

fig.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
print(f"已生成：{OUT}（画布 {W:.2f} × {H:.2f} in，300 DPI）")
