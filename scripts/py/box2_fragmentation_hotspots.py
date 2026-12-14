"""Box 2 (draft): where fragmentation grew, 1986-2024.
a) Map of the change in the number of fragments containing forest (>= 0.5 ha, as Table S4) per ~10 km cell
   (0.09 deg, 5 x 5 cells of the Fig. 2 grid), from lsmetrics/COL11_FOR_PAPER/05_grid_density.py
   (results/fragments_forest_grid10km.csv; each fragment adds 1 in total, split among the cells it covers by area,
   so the cells sum to the Brazil totals: 1,613,438 in 1986 and 2,283,012 in 2024).
b) Number of fragments containing forest per biome, 1986 vs 2024 (log axis), with % change (Table S4 / S13b, >= 0.5 ha).
c) Mean forest area per fragment, 1986 vs 2024 (log axis), with % change.
Print size 190 x 105 mm.
Usage: python3 scripts/py/box2_fragmentation_hotspots.py <repo_root> <fragments_forest_grid10km.csv> <fig2_rasters_dir> [outdir]"""
import os, sys, numpy as np, pandas as pd, rasterio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import BIOME_COLORS as BC, MM
root, grid_csv, indir = sys.argv[1:4]
out = sys.argv[4] if len(sys.argv) > 4 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "axes.linewidth": 0.5})
AGG = 5

# --- Fig. 2 grid (biome band) --------------------------------------------------------------------
with rasterio.open(os.path.join(indir, "fig2_national_edge_2024.tif")) as r:
    bio = r.read(3); T2 = r.transform
H, W = bio.shape
h, w = H // AGG * AGG, W // AGG * AGG
inside = bio[:h, :w].reshape(h // AGG, AGG, w // AGG, AGG).max(axis=(1, 3)) > 0
# --- fragments containing forest per ~10 km cell (lsmetrics/COL11_FOR_PAPER, step 5) ---------------
# grid rows/cols start 20 cells west/north of the Fig. 2 origin (0.09 deg = 5 x 0.018 deg)
g = pd.read_csv(grid_csv).pivot_table(index=["row", "col"], columns="year", values="n_fragments_forest",
                                      fill_value=0).reset_index()
n0 = np.zeros(inside.shape); n1 = np.zeros(inside.shape)
rr, cc = g.row.values - 20, g.col.values - 20
ok = (rr >= 0) & (rr < n0.shape[0]) & (cc >= 0) & (cc < n0.shape[1])
n0[rr[ok], cc[ok]] = g[1986].values[ok]; n1[rr[ok], cc[ok]] = g[2024].values[ok]
print(f"Brazil: {g[1986].sum():,.0f} -> {g[2024].sum():,.0f} fragments containing forest (cells kept: "
      f"{g[2024].values[ok].sum() / g[2024].sum():.2%})")
d = n1 - n0; occ = (n0 + n1) > 0
# --- classes: change in the number of fragments per cell (~100 km2) ----------------------------------
BR = [-np.inf, -20, -5, 5, 20, 50, 100, np.inf]
cls = np.zeros(d.shape, int)
cls[inside] = 1                                              # no fragment containing forest
cls[occ] = 2 + np.digitize(d[occ], BR[1:-1])                 # 2..8
COL = ["#ffffff", "#f4f4f4", "#3b6ea8", "#9cbad8", "#e6e6e6", "#fde0a2", "#f6a04d", "#d7301f", "#7f0000"]
LAB = [None, None, "lost >20", "lost 5–20", "−5 to +5", "gained 5–20", "gained 20–50", "gained 50–100", "gained >100"]
gain = d[d > 0].sum()
print(f"cells with fragments: {occ.sum()}, gained >5: {(d[occ] > 5).mean():.1%}; cells gaining >50 hold "
      f"{d[d > 50].sum() / gain:.1%} of the gross gain ({(d[occ] > 50).mean():.1%} of cells)")

fig = plt.figure(figsize=(190 * MM, 105 * MM), dpi=300)
ax = fig.add_axes([0.0, 0.02, 0.56, 0.9]); ax.axis("off")
ext = [T2.c, T2.c + w * T2.a, T2.f + h * T2.e, T2.f]   # 0.09 deg cells
# forest underneath (as Fig. 2): 2 km forest cover, muted green, opacity by % forest
UNEXPOSED = "#b9cfa9"
with rasterio.open(os.path.join(indir, "fig2_national_forest_2024.tif")) as r:
    fp = r.read(1).astype(float); fb = r.bounds
base = np.zeros(fp.shape + (4,)); base[..., :3] = matplotlib.colors.to_rgb(UNEXPOSED)
base[..., 3] = np.where(fp > 0, 0.08 + 0.42 * fp / 100.0, 0)
ax.imshow(base, extent=[fb.left, fb.right, fb.bottom, fb.top], interpolation="nearest", zorder=0.9)
cmap = ListedColormap(COL); rgba = cmap(BoundaryNorm(np.arange(-0.5, 9.5), 9)(cls))
rgba[..., 3] = np.where(np.isin(cls, [0, 1, 4]), 0, 1)       # little change / no fragments: forest layer shows
ax.imshow(rgba, zorder=1, extent=ext,
          interpolation="nearest")
bs = bio[::10, ::10]; ebs = [T2.c, T2.c + W * T2.a, T2.f + H * T2.e, T2.f]
for code in range(1, 7):
    cs = ax.contour((bs == code).astype(float), levels=[0.5], colors="#222222", linewidths=0.45, extent=ebs,
                    origin="upper")
    cs.set_path_effects([pe.Stroke(linewidth=1.4, foreground="white"), pe.Normal()])
ax.set_xlim(-74.1, -34.6); ax.set_ylim(-34.0, 5.4); ax.set_aspect("equal")
NAMES = {"Amazon": (-63, -4), "Caatinga": (-40.5, -8), "Cerrado": (-48, -13.5), "Pantanal": (-60.5, -19),
         "Atlantic\nForest": (-44.5, -21.5), "Pampa": (-55, -31.5)}
for k, (x, y) in NAMES.items():
    ax.text(x, y, k, fontsize=6.5, style="italic", ha="center", va="center", color="#222222", linespacing=0.9,
            path_effects=[pe.withStroke(linewidth=1.8, foreground="white")])
fig.text(0.012, 0.965, "a) Change in the number of fragments, 1986–2024", fontsize=8.5,
         fontweight="bold", va="top")
hand = [Patch(facecolor=COL[i], edgecolor="#999999", lw=0.3) for i in range(8, 1, -1) if i != 4]
hand.insert(4, Patch(facecolor=UNEXPOSED, alpha=0.6, edgecolor="#999999", lw=0.3))
ax.legend(hand, ["gained >100", "gained 50–100", "gained 20–50", "gained 5–20", "stable forest (−5 to +5)",
                 "lost 5–20", "lost >20"], title="Fragments per cell", title_fontsize=6.8, loc="lower left", bbox_to_anchor=(0.0, 0.02), frameon=False, fontsize=6.5,
          handlelength=1.3, handleheight=1.0, labelspacing=0.3, borderaxespad=0)

# --- b, c: 1986 vs 2024 per biome, absolute values (log axis) with % change (Table S13b) ------------
t = pd.read_csv(f"{root}/outputs/col11/tables/tableS13b_fragments_summary.csv").set_index("biome")
order = ["Brazil", "Atlantic Forest", "Cerrado", "Amazon", "Pampa", "Caatinga", "Pantanal"]
PAN = [("b) Number of\nfragments", "forest fragments 1986 (thousand)", "forest fragments 2024 (thousand)",
        lambda v: f"{v:,.0f}k" if v >= 10 else f"{v:.1f}k", (0.4, 4000), [1, 10, 100, 1000], ["1k", "10k", "100k", "1M"]),
       ("c) Mean forest area\nper fragment", "mean forest per fragment 1986 (ha)", "mean forest per fragment 2024 (ha)",
        lambda v: f"{v:,.0f} ha", (12, 8000), [10, 100, 1000], ["10", "100", "1,000"])]
y = np.arange(len(order))[::-1]
for i, (ttl, c0, c1, fmt, xl, xt, xtl) in enumerate(PAN):
    bx = fig.add_axes([0.655 + i * 0.19, 0.16, 0.1, 0.7])
    for yy, bm in zip(y, order):
        v0, v1 = t.loc[bm, c0], t.loc[bm, c1]; col = BC[bm]
        bx.annotate("", xy=(v1, yy), xytext=(v0, yy),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.2, mutation_scale=7, shrinkA=2.5, shrinkB=2.5))
        bx.plot(v0, yy, "o", ms=3.6, mfc="white", mec=col, mew=0.9, zorder=3)
        bx.plot(v1, yy, "o", ms=3.6, mfc=col, mec=col, zorder=3)
        pct = t.loc[bm, "change (%)"] if i == 0 else 100 * (v1 / v0 - 1)
        bx.text(1.03, yy, f"{fmt(v1)}\n({pct:+.0f}%)", va="center", ha="left", fontsize=6, color="#222222",
                transform=bx.get_yaxis_transform(), linespacing=0.95,
                fontweight="bold" if bm == "Brazil" else "normal")
    bx.set_xscale("log"); bx.set_xlim(*xl)
    bx.set_xticks(xt); bx.set_xticklabels(xtl, fontsize=5.8); bx.minorticks_off()
    bx.set_xlabel("fragments (log scale)" if i == 0 else "ha (log scale)", fontsize=6, labelpad=2)
    bx.set_ylim(-0.6, len(order) - 0.4); bx.set_yticks(y if i == 0 else [])
    if i == 0:
        bx.set_yticklabels([o.replace("Atlantic Forest", "Atlantic\nForest") for o in order], fontsize=7, linespacing=0.9)
        for tl, bm in zip(bx.get_yticklabels(), order):
            tl.set_color(BC[bm]); tl.set_fontweight("bold" if bm == "Brazil" else "normal")
    for s_ in ("top", "right", "left"): bx.spines[s_].set_visible(False)
    bx.tick_params(width=0.5, length=2, axis="x"); bx.tick_params(axis="y", length=0)
    bx.grid(axis="x", color="#e5e5e5", lw=0.4); bx.set_axisbelow(True)
    fig.text(0.655 + i * 0.19 - (0.07 if i == 0 else 0), 0.965, ttl, fontsize=8, fontweight="bold", va="top")
from matplotlib.lines import Line2D
fig.legend([Line2D([], [], marker="o", ls="", mfc="white", mec="#444444", ms=3.6),
            Line2D([], [], marker="o", ls="", mfc="#444444", mec="#444444", ms=3.6)], ["1986", "2024"],
           loc="upper left", bbox_to_anchor=(0.645, 0.885), ncol=2, frameon=False, fontsize=6.5, handletextpad=0.2,
           columnspacing=1.0)
fig.text(0.6, 0.004, "Fragments containing forest ≥0.5 ha (Table S4).\n"
         "a) fragments gained or lost per ~10 km cell.", fontsize=5.8, color="#555555", linespacing=1.05, va="bottom")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/box2_fragmentation_hotspots.png", dpi=300)
fig.savefig(f"{out}/box2_fragmentation_hotspots.pdf")
fig.savefig(f"{out}/box2_fragmentation_hotspots_100dpi.png", dpi=100)
print("ok")
