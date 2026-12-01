# -*- coding: utf-8 -*-
"""
学科分布聚类图（补模板论文 Fig.8 的位置）
  面板 A：学科类别共现网络（节点=WoS 学科类别，大小=文献数，聚类着色）
  面板 B：TOP 学科逐年结构（堆叠柱，占比归一化到 100%）
  · 数据源：题录 SC 字段（Web of Science Categories），跨学科文献可计多个类别
运行：D:\\Python314\\python.exe 学科分布图绘制代码.py
输出：学科分布图.png（300 DPI）
"""
import sys, math, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\脑机接口论文\.tmp")
from figlib import load, VOS, draw_network
from collections import Counter, defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

MIN_DOC = 12      # 参与网络的学科最低文献数
TOP_BAR = 9       # 面板 B 展示的学科数
YEARS = ["2022", "2023", "2024", "2025", "2026"]
OUT = "学科分布图.png"

rows, keep = load()
sc = Counter(); scy = defaultdict(Counter); cooc = Counter()
for d in keep:
    cats = [s.strip() for s in (d.get("SC", "") or "").split(";") if s.strip()]
    if not cats: continue
    py = d.get("PY", "")
    for c in cats:
        sc[c] += 1
        if py: scy[c][py] += 1
    for i in range(len(cats)):
        for j in range(i + 1, len(cats)): cooc[(cats[i], cats[j])] += 1

print(f"学科类别 {len(sc)} 个；≥{MIN_DOC} 篇的 {sum(1 for v in sc.values() if v >= MIN_DOC)} 个")
print("TOP12 学科：")
for k, v in sc.most_common(12): print(f"   {v:4d}  {k}")

# ---------- 面板 A：共现网络 ----------
keep_cats = [k for k, v in sc.items() if v >= MIN_DOC]
draw_network({k: sc[k] for k in keep_cats}, dict(cooc),
             r"D:\脑机接口论文\英文文献图_新版\_tmp_学科网络.png",
             title="", top_n=None, min_edge=8, label_top=30,
             figsize=(9.0, 7.6), node_size_scale=1500, k_scale=1.5)

# ---------- 面板 B：逐年堆叠 ----------
top_cats = [k for k, _ in sc.most_common(TOP_BAR)]
mat = np.array([[scy[c][y] for y in YEARS] for c in top_cats], dtype=float)
share = mat / mat.sum(axis=0, keepdims=True) * 100
print("\n各学科逐年占比（%）：")
for i, c in enumerate(top_cats):
    print(f"   {c[:38]:<40}", " ".join(f"{v:5.1f}" for v in share[i]))

PAL = ["#4E79A7", "#E15759", "#F28E2B", "#59A14F", "#B07AA1", "#76B7B2",
       "#EDC948", "#9C755F", "#BAB0AC"]
fig, axes = plt.subplots(1, 2, figsize=(15.2, 7.4),
                         gridspec_kw={"width_ratios": [1.15, 1.0]})

# 面板 A 贴网络图
ax = axes[0]
img = plt.imread(r"D:\脑机接口论文\英文文献图_新版\_tmp_学科网络.png")
ax.imshow(img); ax.axis("off")
ax.set_title("A  学科类别共现网络", fontsize=13, fontweight="bold", pad=10)

# 面板 B 堆叠柱
ax = axes[1]
x = np.arange(len(YEARS)); bott = np.zeros(len(YEARS))
for i, c in enumerate(top_cats):
    ax.bar(x, share[i], bottom=bott, width=0.62, color=PAL[i % len(PAL)],
           edgecolor="white", lw=0.7, label=c)
    for xi, v, b in zip(x, share[i], bott):
        if v > 4.5:
            ax.text(xi, b + v / 2, f"{v:.0f}", ha="center", va="center",
                    fontsize=8, color="white", fontweight="bold")
    bott += share[i]
ax.set_xticks(x); ax.set_xticklabels(YEARS, fontsize=11)
ax.set_ylabel("占当年学科标注总数的比例（%）", fontsize=11.5, fontweight="bold")
ax.set_ylim(0, 100)
ax.legend(fontsize=8.8, loc="center left", bbox_to_anchor=(1.02, 0.5),
          frameon=False, title="学科类别")
ax.set_title("B  TOP9 学科的逐年结构", fontsize=13, fontweight="bold", pad=10)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
ax.grid(axis="y", ls=":", alpha=0.3); ax.set_axisbelow(True)

fig.suptitle("图 X　学科分布结构（WoS 学科类别，跨学科文献重复计列；N=1015）",
             fontsize=13.5, fontweight="bold", y=1.00)
fig.tight_layout()
fig.savefig(OUT, dpi=300, facecolor="white")
os.remove(r"D:\脑机接口论文\英文文献图_新版\_tmp_学科网络.png")
print(f"已生成：{OUT}")
