# -*- coding: utf-8 -*-
"""
战略坐标图（Strategic Diagram / Callon 中心度—密度四象限）
  · 在关键词聚类结果上，计算每个主题簇的「内部密度」与「外部中心度」
      密度 density   = 2×簇内共现边权 / (n_c×(n_c−1))
      中心度 centrality = 2×簇外共现边权 / (n_c×(N−n_c))
  · 象限含义：右上=核心驱动主题，左上=高度发展但孤立，右下=基础/横向主题，左下=新兴或衰退
  · 口径与《关键词时间线图》一致：KeyWords Plus、总频次≥8、共现≥4、resolution=2.5
运行：D:\\Python314\\python.exe 战略坐标图绘制代码.py
输出：战略坐标图.png（300 DPI）
"""
import sys, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\脑机接口论文\.tmp")
from figlib import load, norm_kw
from collections import Counter, defaultdict
import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

MIN_TOT, MIN_EDGE, RES, MAXC = 8, 4, 2.5, 11
OUT = "战略坐标图.png"

# ---------- 1. 网络与聚类 ----------
rows, keep = load()
cnt, cooc = Counter(), Counter()
for x in keep:
    ks, seen = [], set()
    for k in (x.get("ID", "") or "").split(";"):
        if not k.strip(): continue
        n = norm_kw(k)
        if n in seen: continue
        seen.add(n); ks.append(n); cnt[n] += 1
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)): cooc[(ks[i], ks[j])] += 1

nodes = [k for k, v in cnt.items() if v >= MIN_TOT]
G = nx.Graph(); G.add_nodes_from(nodes)
for (a, b), w in cooc.items():
    if a in G and b in G and w >= MIN_EDGE: G.add_edge(a, b, weight=w)
coms = [c for c in sorted(greedy_modularity_communities(G, weight="weight", resolution=RES),
                          key=len, reverse=True) if len(c) >= 3][:MAXC]
kept = set().union(*coms)
N = len(kept)
cid = {k: i for i, c in enumerate(coms) for k in c}

FIX = {"Eeg": "EEG", "Bci": "BCI", "Ai": "AI", "Ssvep": "SSVEP", "Erp": "ERP",
       "Cnn": "CNN", "Emg": "EMG", "Fmri": "fMRI"}
def disp(k):
    d = k.replace("-", " ").lower()
    return " ".join(FIX.get(w.capitalize(), w) for w in d.split())

# ---------- 2. 密度 / 中心度 ----------
inw = Counter(); outw = Counter(); size = Counter()
for (a, b), w in cooc.items():
    if a in kept and b in kept and w >= MIN_EDGE:
        if cid[a] == cid[b]: inw[cid[a]] += w
        else: outw[cid[a]] += w; outw[cid[b]] += w
for k in kept: size[cid[k]] += cnt[k]

stat = []
for i, c in enumerate(coms):
    nc = len(c)
    den = 2 * inw[i] / (nc * (nc - 1)) if nc > 1 else 0
    cen = 2 * outw[i] / (nc * (N - nc)) if nc < N else 0
    stat.append(dict(i=i, nc=nc, den=den, cen=cen, tot=size[i],
                     top=disp(max(c, key=lambda k: cnt[k]))))
print(f"{'簇':<5}{'词数':>5}{'密度':>10}{'中心度':>10}{'总频次':>8}  代表词")
for s in stat:
    print(f"#{s['i']:<4}{s['nc']:>5}{s['den']:>10.3f}{s['cen']:>10.3f}{s['tot']:>8}  {s['top']}")

xc = sum(s["cen"] for s in stat) / len(stat)
yc = sum(s["den"] for s in stat) / len(stat)
print(f"\n象限分割线：中心度均值 {xc:.3f}　密度均值 {yc:.3f}")

# ---------- 3. 绘图 ----------
CLRCYC = ["#E31A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7F00", "#A65628",
          "#F781BF", "#159090", "#B8B800", "#6A3D9A", "#666666"]
fig, ax = plt.subplots(figsize=(9.6, 8.0))
tmax = max(s["tot"] for s in stat)
for s in stat:
    r = 260 + 2100 * (s["tot"] / tmax)
    ax.scatter(s["cen"], s["den"], s=r, color=CLRCYC[s["i"] % len(CLRCYC)],
               alpha=0.62, edgecolors="white", linewidths=1.6, zorder=3)
    lab = f"#{s['i']} {s['top']}"
    ax.annotate(lab, (s["cen"], s["den"]), fontsize=9.6, fontweight="bold",
                color="#202020", ha="center", va="center", zorder=4)

# 分割线（均值）
ax.axvline(xc, color="#666", ls="--", lw=1.1, zorder=2)
ax.axhline(yc, color="#666", ls="--", lw=1.1, zorder=2)
sp_x = [s["cen"] for s in stat]; sp_y = [s["den"] for s in stat]
mx = (max(sp_x) - min(sp_x)) * 0.10 + 0.004
my = (max(sp_y) - min(sp_y)) * 0.12 + 0.004
ax.set_xlim(min(sp_x) - mx, max(sp_x) + mx)
ax.set_ylim(min(sp_y) - my, max(sp_y) + my)

# 象限标注
kw = dict(fontsize=10.5, color="#555", ha="center", va="center", zorder=1)
ax.text(max(sp_x) + mx * 0.55, max(sp_y) + my * 0.55, "核心驱动主题\n（高中心度·高密度）",
        ha="right", va="top", fontsize=10.5, color="#C0392B", fontweight="bold")
ax.text(min(sp_x) - mx * 0.35, max(sp_y) + my * 0.55, "孤立型细分主题\n（低中心度·高密度）",
        ha="left", va="top", fontsize=10.5, color="#2E86C1", fontweight="bold")
ax.text(max(sp_x) + mx * 0.55, min(sp_y) - my * 0.35, "基础/横向主题\n（高中心度·低密度）",
        ha="right", va="bottom", fontsize=10.5, color="#B9770E", fontweight="bold")
ax.text(min(sp_x) - mx * 0.35, min(sp_y) - my * 0.35, "新兴或衰退主题\n（低中心度·低密度）",
        ha="left", va="bottom", fontsize=10.5, color="#7D3C98", fontweight="bold")

ax.set_xlabel("中心度（与外部主题簇的共现强度）", fontsize=12, fontweight="bold")
ax.set_ylabel("密度（簇内关键词的共现强度）", fontsize=12, fontweight="bold")
ax.set_title("图 X　主题战略坐标图（KeyWords Plus 口径，气泡大小=主题簇总频次）",
             fontsize=13, fontweight="bold", pad=14)
ax.grid(ls=":", alpha=0.35); ax.set_axisbelow(True)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout()
fig.savefig(OUT, dpi=300, facecolor="white")
print(f"已生成：{OUT}")
