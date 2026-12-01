# -*- coding: utf-8 -*-
"""
期刊气泡四象限图（补模板论文 Fig.7 的位置）
  · 横轴=载文量，纵轴=篇均被引（Z9 核心合集被引），气泡大小=总被引
  · 颜色=Bradford 分区；核心区（Zone1）期刊全部标注
  · 不依赖 JCR 影响因子（题录无此字段，真实 IF 不可编造）
运行：D:\\Python314\\python.exe 期刊气泡图绘制代码.py
输出：期刊气泡图.png（300 DPI）
"""
import sys, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\脑机接口论文\.tmp")
from figlib import load, num
from collections import Counter, defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

MIN_NP = 4        # 参与散点的最低载文量
LABEL_AC = 6.0    # 篇均被引 ≥ 该值的期刊强制标注
LABEL_NP = 15     # 或载文量 ≥ 该值的期刊强制标注
OUT = "期刊气泡图.png"

rows, keep = load()
np_, nc = Counter(), defaultdict(int)
for d in keep:
    s = d.get("SO", "").strip()
    if not s: continue
    np_[s] += 1; nc[s] += num(d.get("Z9"))

tot = sum(np_.values())
zone, acc = {}, 0
items = np_.most_common()
for k, v in items:
    acc += v
    zone[k] = 1
    if acc >= tot / 3: break
z1 = len(zone)
acc2 = 0
for k, v in items[z1:]:
    acc2 += v; zone[k] = 2
    if acc2 + sum(u for _, u in items[:z1]) >= 2 * tot / 3: break
for k, _ in items:
    zone.setdefault(k, 3)
print(f"期刊 {len(np_)} 种：Zone1 {sum(1 for v in zone.values() if v == 1)} 种、"
      f"Zone2 {sum(1 for v in zone.values() if v == 2)} 种、Zone3 {sum(1 for v in zone.values() if v == 3)} 种")

SHORT = {
 "IEEE TRANSACTIONS ON NEURAL SYSTEMS AND REHABILITATION ENGINEERING": "IEEE TNSRE",
 "IEEE TRANSACTIONS ON BIOMEDICAL ENGINEERING": "IEEE TBME",
 "IEEE JOURNAL OF BIOMEDICAL AND HEALTH INFORMATICS": "IEEE JBHI",
 "IEEE TRANSACTIONS ON NEURAL NETWORKS AND LEARNING SYSTEMS": "IEEE TNNLS",
 "JOURNAL OF NEURAL ENGINEERING": "J. Neural Eng.",
 "JOURNAL OF NEUROENGINEERING AND REHABILITATION": "J. NeuroEng. Rehabil.",
 "FRONTIERS IN HUMAN NEUROSCIENCE": "Front. Hum. Neurosci.",
 "FRONTIERS IN NEUROSCIENCE": "Front. Neurosci.",
 "FRONTIERS IN NEUROLOGY": "Front. Neurol.",
 "FRONTIERS IN NEUROROBOTICS": "Front. Neurorobot.",
 "BIOMEDICAL SIGNAL PROCESSING AND CONTROL": "Biomed. Signal Process. Control",
 "JOURNAL OF NEUROSCIENCE METHODS": "J. Neurosci. Methods",
 "NEUROSCIENCE LETTERS": "Neurosci. Lett.",
 "NEUROSCIENCE & BIOBEHAVIORAL REVIEWS": "Neurosci. Biobehav. Rev.",
 "NEURAL COMPUTING & APPLICATIONS": "Neural Comput. Appl.",
 "COMPUTERS IN BIOLOGY AND MEDICINE": "Comput. Biol. Med.",
 "MEDICAL & BIOLOGICAL ENGINEERING & COMPUTING": "Med. Biol. Eng. Comput.",
 "IEEE TRANSACTIONS ON INSTRUMENTATION AND MEASUREMENT": "IEEE TIM",
 "IEEE SENSORS JOURNAL": "IEEE Sensors J.",
 "EXPERT SYSTEMS WITH APPLICATIONS": "Expert Syst. Appl.",
 "APPLIED SCIENCES-BASEL": "Applied Sciences",
 "BIOMEDICAL ENGINEERING ONLINE": "BioMed. Eng. OnLine",
 "COGNITIVE NEURODYNAMICS": "Cogn. Neurodyn.",
 "IEEE TRANSACTIONS ON COGNITIVE AND DEVELOPMENTAL SYSTEMS": "IEEE TCDS",
 "NEUROREHABILITATION AND NEURAL REPAIR": "Neurorehabil. Neural Repair",
 "HUMAN BRAIN MAPPING": "Hum. Brain Mapp.",
 "CLINICAL NEUROPHYSIOLOGY": "Clin. Neurophysiol.",
 "JOURNAL OF NEUROPHYSIOLOGY": "J. Neurophysiol.",
}
def short(s): return SHORT.get(s, s.title()[:34])

sel = {k: v for k, v in np_.items() if v >= MIN_NP}
ZC = {1: "#C0392B", 2: "#F28E2B", 3: "#BDC3C7"}
ncmax = max(nc[k] for k in sel)
xs = [v for v in sel.values()]
ys = [nc[k] / v for k, v in sel.items()]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
print(f"分割线：载文量均值 {mx:.1f} 篇、篇均被引均值 {my:.2f} 次")

fig, ax = plt.subplots(figsize=(11.0, 7.8))
for k, v in sorted(sel.items(), key=lambda kv: -nc[kv[0]]):
    ac = nc[k] / v
    s = 55 + 620 * (nc[k] / ncmax)
    ax.scatter(v, ac, s=s, color=ZC[zone[k]], alpha=0.45 if zone[k] != 1 else 0.75,
               edgecolors="white" if zone[k] == 3 else "#333", linewidths=0.9, zorder=3)

# 标注（核心区 + 高被引/高载文）
placed = []
def fits(x0, x1, y0, y1):
    for a0, a1, b0, b1 in placed:
        if not (x1 < a0 or x0 > a1 or y1 < b0 or y0 > b1): return False
    return True
for k, v in sorted(sel.items(), key=lambda kv: -nc[kv[0]]):
    ac = nc[k] / v
    if not (zone[k] == 1 or ac >= LABEL_AC or v >= LABEL_NP): continue
    d = short(k); w_ = len(d) * 8.4 * 0.52 / 72 * 1.0 + 0.02
    base = math.sqrt(nc[k] / ncmax) * 0.34
    for dx, dy in ((0.0, base + 0.35), (0.0, -(base + 0.35)),
                   (w_ + 0.5, 0.0), (-(w_ + 0.5), 0.0),
                   (0.0, base + 1.0), (0.0, -(base + 1.0))):
        cx, cy = v + dx, ac + dy
        x0, x1 = cx - w_ / 2 * 1.0, cx + w_ / 2 * 1.0
        if fits(x0, x1, cy - 0.28, cy + 0.28):
            placed.append((x0, x1, cy - 0.28, cy + 0.28))
            ax.annotate(d, (v, ac), xytext=(cx, cy), ha="center", va="center",
                        fontsize=8.4, color="#1a1a1a", zorder=4,
                        arrowprops=dict(arrowstyle="-", lw=0.5, color="#9AA0A6",
                                        shrinkA=2, shrinkB=2))
            break

ax.axvline(mx, color="#666", ls="--", lw=1.1, zorder=2)
ax.axhline(my, color="#666", ls="--", lw=1.1, zorder=2)
xmax = max(xs); ymax = max(ys)
ax.text(xmax * 0.995, ymax * 1.02, "高产出·高影响\n（核心承载期刊）", ha="right", va="top",
        fontsize=11, color="#C0392B", fontweight="bold")
ax.text(1.0, ymax * 1.02, "低产出·高影响\n（精品/新锐期刊）", ha="left", va="top",
        fontsize=11, color="#B9770E", fontweight="bold")
ax.text(xmax * 0.995, 0.0, "高产出·低影响\n（规模化载体）", ha="right", va="bottom",
        fontsize=11, color="#2E86C1", fontweight="bold")
ax.text(1.0, 0.0, "低产出·低影响\n（长尾期刊）", ha="left", va="bottom",
        fontsize=11, color="#7D3C98", fontweight="bold")
ax.set_xlabel("期刊载文量（篇）", fontsize=12, fontweight="bold")
ax.set_ylabel("篇均被引（次/篇，WoS 核心合集 Z9）", fontsize=12, fontweight="bold")
handles = [plt.Line2D([], [], marker="o", ls="", mfc=ZC[1], mec="#333", ms=11,
                      label="Zone 1 核心区"),
           plt.Line2D([], [], marker="o", ls="", mfc=ZC[2], mec="#333", ms=9,
                      label="Zone 2 相关区"),
           plt.Line2D([], [], marker="o", ls="", mfc=ZC[3], mec="#333", ms=8,
                      label="Zone 3 外围区")]
ax.legend(handles=handles, loc="upper right", fontsize=9.5, frameon=True)
ax.set_title("图 X　期刊载文量与被引表现的四象限分布（气泡大小=总被引；N=1015，共 225 种期刊）",
             fontsize=12.5, fontweight="bold", pad=12)
ax.set_xlim(0.2, xmax * 1.12); ax.set_ylim(-0.3, ymax * 1.10)
ax.grid(ls=":", alpha=0.35); ax.set_axisbelow(True)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout()
fig.savefig(OUT, dpi=300, facecolor="white")
print(f"已生成：{OUT}")
print("\n核心区（Zone 1）期刊：")
for k, v in np_.most_common(7):
    print(f"   {v:>3} 篇  篇均 {nc[k]/v:6.2f}  总被引 {nc[k]:>5}  {short(k)}")
