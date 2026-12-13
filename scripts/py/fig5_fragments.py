"""Fig. 5 (proposed main figure): native-vegetation fragments containing forest, 1986-2024 (Table S13).
a) Number of fragments (log scale), Brazil and biomes, with the 1986-2024 % change labelled at 2024.
b) Mean forest area per fragment, 1986 vs 2024 (log scale), with % change labelled.
Drawn at print size for Elsevier/PECON: 190 mm wide (double column), 7-8 pt Arial-metric font.
Usage: python3 scripts/py/fig5_fragments.py <repo_root> [outdir] [--min05]
  --min05: drop fragments <0.5 ha (below the MapBiomas minimum mapping area), as in the exposure metric."""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import BIOME_COLORS as BC, MM
root = sys.argv[1]
args = [a for a in sys.argv[2:] if not a.startswith("--")]
MIN05 = "--min05" in sys.argv
out = args[0] if args else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "axes.linewidth": 0.5,
                     "xtick.major.width": 0.5, "ytick.major.width": 0.5})
f = pd.read_csv(f"{root}/outputs/col11/tables/tableS13_fragments_size_class.csv")
if MIN05: f = f[f.size_class != "<0.5 ha"]
g = f.groupby(["biome", "year"]).agg(n=("n_fragments_forest", "sum"), a=("forest_area_ha", "sum")).reset_index()
g["mean"] = g.a / g.n
g["idx"] = g.n / g.groupby("biome").n.transform(lambda s: s.iloc[0])
order = ["Brazil", "Amazon", "Caatinga", "Cerrado", "Atlantic Forest", "Pampa", "Pantanal"]
fig = plt.figure(figsize=(190 * MM, 82 * MM), dpi=300)
ax = fig.add_axes([0.115, 0.14, 0.37, 0.76]); bx = fig.add_axes([0.735, 0.14, 0.25, 0.76])
# a) relative number of fragments
ends = []
for bm in order:
    s = g[g.biome == bm].sort_values("year")
    ax.plot(s.year, s.n, color=BC[bm], lw=1.8 if bm == "Brazil" else 1.1, zorder=3 if bm == "Brazil" else 2)
    n0, n1 = s.n.iloc[0], s.n.iloc[-1]
    ends.append([bm, n1, f"{bm}  +{(n1 / n0 - 1) * 100:.0f}%"])
ax.set_yscale("log"); ticks = [1e3, 3e3, 1e4, 3e4, 1e5, 3e5, 1e6, 3e6]
ax.yaxis.set_major_locator(FixedLocator(ticks)); ax.yaxis.set_minor_locator(NullLocator())
ax.set_yticklabels(["1,000", "3,000", "10,000", "30,000", "100,000", "300,000", "1 M", "3 M"]); ax.set_ylim(500, 3.5e6)
ax.set_xlim(1986, 2024); ax.set_xticks([1986, 1995, 2005, 2015, 2024])
# de-overlap end labels (in log space)
ends.sort(key=lambda e: e[1]); ly = []
for e in ends:
    y = np.log10(e[1])
    if ly and y - ly[-1] < 0.16: y = ly[-1] + 0.16
    ly.append(y)
for e, y in zip(ends, ly):
    ax.annotate(e[2], (2024, e[1]), xytext=(2025.2, 10 ** y), textcoords="data", va="center", fontsize=7,
                color=BC[e[0]], fontweight="bold" if e[0] == "Brazil" else "normal", annotation_clip=False,
                arrowprops=dict(arrowstyle="-", color=BC[e[0]], lw=0.4, shrinkA=0, shrinkB=1))
ax.set_ylabel("Native fragments containing forest\n(number, log scale)", fontsize=7.5)
ax.set_title("a) Number of fragments", loc="left", fontsize=8.5, fontweight="bold")
# b) mean forest per fragment, dumbbell
yy = np.arange(len(order))[::-1]
for y, bm in zip(yy, order):
    s = g[g.biome == bm].set_index("year")
    m0, m1 = s.loc[1986, "mean"], s.loc[2024, "mean"]
    bx.annotate("", xy=(m1, y), xytext=(m0, y), arrowprops=dict(arrowstyle="-|>", color=BC[bm], lw=1.2,
                                                                mutation_scale=7, shrinkA=2, shrinkB=1))
    bx.scatter([m0], [y], s=16, facecolor="white", edgecolor=BC[bm], lw=1, zorder=3)
    bx.scatter([m1], [y], s=16, color=BC[bm], zorder=3)
    bx.text(max(m0, m1) * 1.25, y, f"{(m1 / m0 - 1) * 100:+.0f}%".replace("-", "\u2212"), va="center", fontsize=7, color=BC[bm],
            fontweight="bold" if bm == "Brazil" else "normal")
bx.set_xscale("log"); bx.set_xlim(12, 12000)
bx.xaxis.set_major_locator(FixedLocator([10, 30, 100, 300, 1000, 3000])); bx.xaxis.set_minor_locator(NullLocator())
bx.set_xticklabels(["10", "30", "100", "300", "1,000", "3,000"])
bx.set_yticks(yy); bx.set_yticklabels(order)
for t, bm in zip(bx.get_yticklabels(), order):
    t.set_color(BC[bm]); t.set_fontweight("bold" if bm == "Brazil" else "normal")
bx.set_ylim(-0.6, len(order) - 0.4)
bx.set_xlabel("Mean forest area per fragment (ha, log scale)", fontsize=7.5)
bx.set_title("b) Fragment size", loc="left", fontsize=8.5, fontweight="bold")
bx.scatter([], [], s=16, facecolor="white", edgecolor="#555555", lw=1, label="1986")
bx.scatter([], [], s=16, color="#555555", label="2024")
bx.legend(loc="lower right", bbox_to_anchor=(1.0, 0.985), ncol=2, frameon=False, fontsize=7, handletextpad=0.2, borderaxespad=0.0, columnspacing=0.8)
for a_ in (ax, bx):
    a_.grid(color="#ececec", lw=0.5); a_.set_axisbelow(True)
    for sp in ["top", "right"]: a_.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: a_.spines[sp].set_color("#888888")
    a_.tick_params(length=2, labelsize=7, color="#888888")
os.makedirs(out, exist_ok=True)
sfx = "_min05ha" if MIN05 else ""
fig.savefig(f"{out}/fig5_fragments{sfx}.png", dpi=300); fig.savefig(f"{out}/fig5_fragments{sfx}.pdf")
print("ok")
