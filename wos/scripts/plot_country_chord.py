# -*- coding: utf-8 -*-
"""
国家/地区合作弦图（Chord Diagram）—— 替代世界地图展示国际合作结构
  · 圆弧长度 ∝ 该国的双边合作总篇数；彩带粗细 ∝ 两国合作篇数
  · 数据源：题录 C1 字段（按方括号深度切割 → 国别归一化），与图 3 同口径
运行：D:\\Python314\\python.exe 国家合作弦图绘制代码.py
输出：国家合作弦图.png（300 DPI）
"""
import sys, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\脑机接口论文\.tmp")
from figlib import load, doc_countries, num
from collections import Counter, defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
import matplotlib.patches as mpatches

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

TOP_N = 20      # 参与弦图的国家数
MIN_EDGE = 2    # 最低双边合作篇数
OUT = "国家合作弦图.png"

# ---------- 1. 国家合作矩阵 ----------
rows, keep = load()
cnt, edges = Counter(), Counter()
for d in keep:
    ct = doc_countries(d)
    for c in ct: cnt[c] += 1
    cl = sorted(ct)
    for i in range(len(cl)):
        for j in range(i + 1, len(cl)): edges[(cl[i], cl[j])] += 1

nodes = [c for c, _ in cnt.most_common(TOP_N)]
nodes = [c for c in nodes if sum(w for (a, b), w in edges.items() if a == c or b == c) > 0]
idx = {c: i for i, c in enumerate(nodes)}
M = np.zeros((len(nodes), len(nodes)))
for (a, b), w in edges.items():
    if a in idx and b in idx and w >= MIN_EDGE:
        M[idx[a], idx[b]] = w; M[idx[b], idx[a]] = w
W = M.sum(axis=1)
print(f"参与国家 {len(nodes)} 个，双边关系 {int((M > 0).sum() / 2)} 对")
print("合作强度 TOP10：")
pairs = sorted(((M[i, j], nodes[i], nodes[j]) for i in range(len(nodes))
                for j in range(i + 1, len(nodes)) if M[i, j] > 0), reverse=True)
for w, a, b in pairs[:10]: print(f"   {int(w):3d}  {a} — {b}")

# ---------- 2. 弧段分配 ----------
total = W.sum()
GAP = 0.016 * len(nodes)          # 国家之间的总留白（弧度）
unit = (2 * math.pi - GAP) / total
start, arcs, links_of = [], {}, defaultdict(list)
ang = math.pi / 2
for i, c in enumerate(nodes):
    a0, a1 = ang, ang + W[i] * unit
    arcs[i] = (a0, a1); ang = a1 + GAP / len(nodes)
    start.append(a0)
for i in range(len(nodes)):
    for j in range(len(nodes)):
        if M[i, j] > 0: links_of[i].append(j)
# 每个国家内部按伙伴的角向位置排序，减少彩带交叉
for i in links_of:
    links_of[i].sort(key=lambda j: (arcs[j][0] + arcs[j][1]) / 2)

PAL = ["#E31A1C", "#4E79A7", "#F28E2B", "#59A14F", "#B07AA1", "#76B7B2",
       "#EDC948", "#9C755F", "#FF9DA7", "#86BCB6", "#D37295", "#497E7B",
       "#A0CBE8", "#FABFD2", "#6B4E71", "#2F4B7C", "#FF7F0E", "#8CD790"]
color = {i: PAL[i % len(PAL)] for i in range(len(nodes))}
if "China" in idx: color[idx["China"]] = "#E31A1C"

R = 1.0
def pt(a, r=R): return (r * math.cos(a), r * math.sin(a))
def bez(p0, p2, n=60):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + t ** 2 * np.array(p2)   # 控制点=原点
def arcpts(a0, a1, n=24, r=R):
    t = np.linspace(a0, a1, n)
    return np.c_[r * np.cos(t), r * np.sin(t)]

fig, ax = plt.subplots(figsize=(10.6, 10.0))
ax.set_aspect("equal"); ax.axis("off")

# ---------- 3. 彩带 ----------
used = {i: arcs[i][0] for i in range(len(nodes))}
for w, a_i, b_i in sorted(((M[i, j], i, j) for i in range(len(nodes))
                           for j in range(i + 1, len(nodes)) if M[i, j] > 0)):
    for (i, j) in ((a_i, b_i), (b_i, a_i)):
        pass
    # 两端各取一段宽度 = w*unit，位置按各自内部顺序推进
    seg = {}
    for i in (a_i, b_i):
        other = b_i if i == a_i else a_i
        pos = links_of[i].index(other)
        off = sum(M[i, k] for k in links_of[i][:pos]) * unit
        seg[i] = (used[i] + off, used[i] + off + w * unit)
    A = seg[a_i]; B = seg[b_i]
    p = np.vstack([bez(pt(A[0]), pt(B[1])),
                   arcpts(B[1], B[0])[::-1],
                   bez(pt(B[0]), pt(A[1])),
                   arcpts(A[1], A[0])[::-1]])
    ax.add_patch(mpatches.PathPatch(Path(p), facecolor=color[a_i], edgecolor="none",
                                    alpha=0.42, zorder=1))

# ---------- 4. 外圈弧 + 标签 ----------
for i, c in enumerate(nodes):
    a0, a1 = arcs[i]
    ax.add_patch(mpatches.PathPatch(
        Path(np.vstack([arcpts(a0, a1, 60, R), arcpts(a1, a0, 60, R * 1.035)[::-1]])),
        facecolor=color[i], edgecolor="white", lw=0.8, zorder=3))
    am = (a0 + a1) / 2
    deg = math.degrees(am)
    ha = "left" if math.cos(am) > 0 else "right"
    rot = deg if -90 <= deg <= 90 else deg - 180
    ax.text(R * 1.075 * math.cos(am), R * 1.075 * math.sin(am), c,
            rotation=rot, rotation_mode="anchor", ha=ha, va="center",
            fontsize=9.2, color="#222", zorder=4)

ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.30, 1.30)
ax.set_title("图 X　国家/地区合作弦图（弧长=双边合作总篇数，彩带粗细=两国合作篇数）",
             fontsize=12.5, fontweight="bold", pad=8)
fig.tight_layout()
fig.savefig(OUT, dpi=300, facecolor="white")
print(f"已生成：{OUT}")
