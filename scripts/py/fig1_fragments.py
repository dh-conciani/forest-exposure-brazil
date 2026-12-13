"""Fig. 1 (opens the Results; was Fig. 5): native-vegetation fragments containing forest, 1986-2024 (Table S13),
fragments >= 0.5 ha only (MapBiomas minimum mapping area; same rule as the exposure metrics).
Small multiples in the layout of Fig. 1 (Brazil first, grey; one column per biome), each panel on its
own y scale starting at 0, so trends are comparable in shape without one biome flattening the others:
a) number of fragments (thousands), b) mean forest area per fragment (ha); 1986-2024 % change labelled.
Print size for Elsevier/PECON: 190 x 100 mm (double column), 7-8.5 pt Arial-metric font, 300 dpi.
Usage: python3 scripts/py/fig1_fragments.py <repo_root> [outdir] [--all]   (--all keeps fragments <0.5 ha)"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator, FuncFormatter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import BIOME_COLORS as BC, MM
root = sys.argv[1]
args = [a for a in sys.argv[2:] if not a.startswith("--")]
ALL = "--all" in sys.argv
out = args[0] if args else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "axes.linewidth": 0.5})
f = pd.read_csv(f"{root}/outputs/col11/tables/tableS13_fragments_size_class.csv")
if not ALL: f = f[f.size_class != "<0.5 ha"]
g = f.groupby(["biome", "year"]).agg(n=("n_fragments_forest", "sum"), a=("forest_area_ha", "sum")).reset_index()
g["mean"] = g.a / g.n
BIOMES = ["Brazil", "Amazon", "Caatinga", "Cerrado", "Atlantic Forest", "Pampa", "Pantanal"]
fig = plt.figure(figsize=(190 * MM, 100 * MM), dpi=300)
L, R, T, B = 0.01, 0.995, 0.87, 0.075
GAP = 0.012; cw = (R - L - GAP) / 7
rows = [("n", "a) Number of fragments containing forest (thousands)", lambda v: v / 1000),
        ("mean", "b) Mean forest area per fragment (ha)", lambda v: v)]
rh = (T - B) / 2
fig.add_artist(Rectangle((L, B - 0.005), cw - 0.004, T + 0.085 - B, facecolor="#f2f2f2", edgecolor="none",
                         zorder=-10, transform=fig.transFigure))
for c, bm in enumerate(BIOMES):
    x0 = L + c * cw + (GAP if c > 0 else 0)
    fig.text(x0 + cw / 2 + 0.008, T + 0.055, bm.replace("Atlantic Forest", "Atlantic\nForest"), ha="center", va="center",
             fontsize=8, fontweight="bold" if c == 0 else "normal", color=BC[bm], linespacing=0.9)
    s = g[g.biome == bm].sort_values("year")
    for r, (col, ttl, tf) in enumerate(rows):
        ax = fig.add_axes([x0 + 0.03, T - (r + 1) * rh + 0.045, cw - 0.04, rh - 0.09])
        ax.patch.set_alpha(0)
        v = tf(s[col].values)
        ax.fill_between(s.year, 0, v, color=BC[bm], alpha=0.15, lw=0)
        ax.plot(s.year, v, color=BC[bm], lw=1.3 if bm == "Brazil" else 1.1)
        chg = (s[col].iloc[-1] / s[col].iloc[0] - 1) * 100
        ax.text(0.04 if col == "n" else 0.96, 0.95, f"{chg:+.0f}%".replace("-", "−"), transform=ax.transAxes,
                ha="left" if col == "n" else "right", va="top", fontsize=8, fontweight="bold", color=BC[bm])
        ax.set_ylim(0, v.max() * 1.25); ax.set_xlim(1986, 2024)
        ax.yaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:,.0f}" if y >= 10 or y == 0 else f"{y:,.1f}"))
        ax.set_xticks([1986, 2024]); ax.tick_params(axis="x", labelbottom=(r == 1))
        for lab, ha in zip(ax.get_xticklabels(), ["left", "right"]): lab.set_ha(ha)
        ax.tick_params(length=1.5, labelsize=6.5, color="#888888", pad=1.5)
        ax.grid(axis="y", color="#ececec", lw=0.5); ax.set_axisbelow(True)
        for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]: ax.spines[sp].set_color("#999999")
        if c == 0:
            fig.text(L + 0.004, T - r * rh - 0.005, ttl, fontsize=8.5, fontweight="bold", va="top",
                     bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
for c in range(1, 7):
    xd = L + c * cw + (GAP / 2 if c == 1 else GAP) - 0.006
    fig.add_artist(plt.Line2D([xd, xd], [B - 0.005, T + 0.08], color="#dddddd", lw=0.5, zorder=-9))
sfx = "_all" if ALL else ""
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/fig1_fragments{sfx}.png", dpi=300); fig.savefig(f"{out}/fig1_fragments{sfx}.pdf")
print("ok")
