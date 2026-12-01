# -*- coding: utf-8 -*-
"""
CiteSpace 风格「关键词突现（Citation Bursts）」图 —— 按本论文 1015 篇数据绘制
方法：Kleinberg(2002) 双状态泊松突现模型
  · 关键词口径：KeyWords Plus（ID 字段，归一化），与正文 3.6 节时间演化口径一致
  · 总频次 ≥10 的词参与检测；状态倍数 s=2；转移惩罚 γ=0.3·ln(5)
  · 强度 = 突现期内（基础态成本 − 突现态成本）之和，即对数似然比增益
运行：D:\\Python314\\python.exe 关键词突现图绘制代码.py
输出：关键词突现图.png（300 DPI）
"""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\脑机接口论文\.tmp")
from figlib import load, norm_kw
from collections import Counter, defaultdict
from math import lgamma, log
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# ================== 可调参数 ==================
TOP_N   = 25      # 展示前多少个突现词
MIN_TOT = 10      # 参与检测的最低总频次
S_RATE  = 2.0     # 突现态相对基础态的发生率倍数
GAMMA_F = 0.3     # 转移惩罚系数（γ = GAMMA_F × ln(年数)）
OUT     = "关键词突现图.png"
CAPTION = ""   # 留空则自动生成：图 X　关键词突现强度前 N 位（KeyWords Plus 口径，2022—2026，N=1015）
# ==============================================

# ---------- 1. 数据 ----------
rows, keep = load()
YEARS = ["2022", "2023", "2024", "2025", "2026"]
ndocs = {y: len([x for x in keep if x.get("PY", "") == y]) for y in YEARS}
cnt, first = defaultdict(Counter), {}
for x in keep:
    seen = set()
    for k in (x.get("ID", "") or "").split(";"):
        if not k.strip(): continue
        n = norm_kw(k)
        if n in seen: continue
        seen.add(n)
        cnt[n][x.get("PY", "")] += 1
        if x.get("PY", "").isdigit():
            y_ = int(x["PY"])
            first[n] = min(first.get(n, 9999), y_)   # 首现年 = 最早出现年份

# ---------- 2. Kleinberg 双状态泊松突现检测 ----------
def bursts(r, D, s=S_RATE, tau=None):
    N = len(r)
    tau = tau if tau is not None else GAMMA_F * log(N)
    p = sum(r) / sum(D)                              # 基础发生率（次/篇）
    def emis(t, q):
        m = p * (s ** q) * D[t]
        return -(r[t] * log(m) - m - lgamma(r[t] + 1)) if m > 0 else 0
    C = [[emis(t, q) for t in range(N)] for q in range(2)]
    dp = [[C[q][0] + (tau if q > 0 else 0) for q in range(2)]]; back = []
    for t in range(1, N):
        row, bk = [], []
        for q in range(2):
            cands = [dp[t - 1][q0] + (0 if q0 == q else tau) for q0 in range(2)]
            i = min(range(2), key=lambda z: cands[z])
            row.append(cands[i] + C[q][t]); bk.append(i)
        dp.append(row); back.append(bk)
    q = min(range(2), key=lambda z: dp[N - 1][z])
    states = [0] * N; states[N - 1] = q
    for t in range(N - 1, 0, -1):
        q = back[t - 1][states[t]]; states[t - 1] = q
    if 1 not in states: return None
    strength = sum(C[0][t] - C[1][t] for t in range(N) if states[t] == 1)
    if strength <= 0: return None
    b = states.index(1); e = N - 1 - states[::-1].index(1)
    return strength, YEARS[b], YEARS[e]

res = []
for k, c in cnt.items():
    if sum(c.values()) < MIN_TOT: continue
    out = bursts([c[y] for y in YEARS], [ndocs[y] for y in YEARS])
    if out:
        res.append(dict(kw=k, strength=out[0], begin=out[1], end=out[2],
                        year=first.get(k, YEARS[0]), cnt=sum(c.values()),
                        traj=[c[y] for y in YEARS]))
res.sort(key=lambda x: -x["strength"])
res = res[:TOP_N]
# 显示形式：去连字符；常见缩略词恢复大写（仅影响显示，不影响统计）
FIX = {"Eeg": "EEG", "Bci": "BCI", "Ai": "AI", "Ssvep": "SSVEP",
       "Erp": "ERP", "Cnn": "CNN", "Vr": "VR", "Mi": "MI"}
for z in res:
    d = z["kw"].replace("-", " ")
    d = " ".join(FIX.get(w, w) for w in d.split())
    z["disp"] = d
print(f"检出突现词 {len(res)} 个（阈值内共 {len(res)}，取前 TOP_N）")
for i, z in enumerate(res, 1):
    print(f"{i:>3} {z['kw']:<28} 首现{z['year']}  强度{z['strength']:6.2f}  "
          f"{z['begin']}—{z['end']}  逐年{z['traj']}")

# ---------- 3. 量文字定列宽（英寸） ----------
def measure(texts, fs, fig):
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    out = []
    for t in texts:
        o = ax.text(0.5, 0.5, t, fontsize=fs)
        fig.canvas.draw()
        bb = o.get_window_extent()
        out.append((bb.x1 - bb.x0) / fig.dpi)
        o.remove()
    fig.delaxes(ax); return out

probe = plt.figure(figsize=(10, 8), dpi=100)
F_KW, F_NUM = 10.5, 10.5
kw_w  = max(measure([z["disp"] for z in res], F_KW, probe))
yr_w  = max(measure([str(z["year"]) for z in res], F_NUM, probe))
st_w  = max(measure([f"{z['strength']:.2f}" for z in res], F_NUM, probe))
bt_w  = max(measure([z["begin"] for z in res] + ["Begin"], F_NUM, probe))
hd_w  = max(measure(["Keywords", "Year", "Strength"], F_NUM, probe))
plt.close(probe)

PAD = 0.12
C_KW, C_YR = kw_w + PAD, max(yr_w, hd_w) + PAD
C_ST, C_BT = max(st_w, hd_w) + PAD, bt_w + PAD
C_EN       = C_BT
TL_W       = 1.9                      # 时间条宽度
ROW_H      = 0.243
GAP_COL    = 0.10
W = (0.55 + C_KW + GAP_COL + C_YR + C_ST + C_BT + C_EN + 0.16 + TL_W + 0.55)
H = 1.05 + 0.42 + 0.06 + TOP_N * ROW_H + 0.52          # 标题+表头+行+图题

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.set_xlim(0, W); ax.set_ylim(0, H)
x_kw = 0.55
x_yr = x_kw + C_KW + GAP_COL
x_st = x_yr + C_YR
x_bt = x_st + C_ST
x_en = x_bt + C_BT
x_tl = x_en + C_EN + 0.16
y_head = H - 1.02
y0 = y_head - 0.34
TEAL, RED, GRAY = "#2E7D74", "#E03131", "#9AA0A6"

# 标题
ax.text(W / 2, H - 0.42, f"Top {len(res)} Keywords with the Strongest Citation Bursts",
        ha="center", va="center", fontsize=16, fontweight="bold")
# 表头
ax.text(x_kw, y_head, "Keywords", ha="left",  va="center", fontsize=F_NUM)
ax.text(x_yr, y_head, "Year",     ha="center", va="center", fontsize=F_NUM)
ax.text(x_st, y_head, "Strength", ha="center", va="center", fontsize=F_NUM)
ax.text(x_bt, y_head, "Begin",    ha="center", va="center", fontsize=F_NUM)
ax.text(x_en, y_head, "End",      ha="center", va="center", fontsize=F_NUM)
ax.text(x_tl, y_head, f"{YEARS[0]} - {YEARS[-1]}", ha="left", va="center",
        fontsize=F_NUM, fontweight="bold")
# 时间条年份刻度线（表头下方）
for i in range(len(YEARS) + 1):
    x = x_tl + TL_W * i / len(YEARS)
    ax.plot([x, x], [y_head - 0.12, y_head - 0.18], color="#888", lw=0.6)

for i, z in enumerate(res):
    yc = y0 - (i + 0.5) * ROW_H
    ax.text(x_kw, yc, z["disp"], ha="left", va="center", fontsize=F_KW)
    ax.text(x_yr, yc, str(z["year"]), ha="center", va="center", fontsize=F_NUM)
    ax.text(x_st, yc, f"{z['strength']:.2f}", ha="center", va="center", fontsize=F_NUM)
    ax.text(x_bt, yc, z["begin"], ha="center", va="center", fontsize=F_NUM, fontweight="bold")
    ax.text(x_en, yc, z["end"], ha="center", va="center", fontsize=F_NUM, fontweight="bold")
    # 时间条：全期灰色轨 + 突现期红色段
    ybar = yc
    ax.add_patch(Rectangle((x_tl, ybar - 0.028), TL_W, 0.056, fc=TEAL, ec="none"))
    b_i = YEARS.index(z["begin"]); e_i = YEARS.index(z["end"])
    x1 = x_tl + TL_W * b_i / len(YEARS)
    x2 = x_tl + TL_W * (e_i + 1) / len(YEARS)
    ax.add_patch(Rectangle((x1, ybar - 0.028), x2 - x1, 0.056, fc=RED, ec="none"))
# 图题
n_used = sum(ndocs[y] for y in YEARS)     # 时间轴内的文献数（2022—2026，不含 2027 在线）
caption = CAPTION or (f"图 X　关键词突现强度前 {len(res)} 位"
                      f"（KeyWords Plus 口径，{YEARS[0]}—{YEARS[-1]}，N={n_used}）")
ax.text(W / 2, 0.28, caption, ha="center", va="center",
        fontsize=11.5, fontweight="bold")

fig.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
print(f"\n已生成：{OUT}（画布 {W:.2f} × {H:.2f} in，300 DPI）")
