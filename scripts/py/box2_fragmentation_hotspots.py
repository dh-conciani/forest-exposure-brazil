"""Box 2 (draft): where fragmentation grew, 1986-2024.
a) Map of the change in the number of fragments containing forest (>= 0.5 ha, as Table S4) per ~10 km cell
   (0.09 deg, 5 x 5 cells of the Fig. 2 grid), from lsmetrics/COL11_FOR_PAPER/05_grid_density.py
   (results/fragments_forest_grid10km.csv; each fragment adds 1 in total, split among the cells it covers by area,
   so the cells sum to the Brazil totals: 1,613,438 in 1986 and 2,283,012 in 2024).
b) Change (%) in the number of fragments containing forest, 1986-2024, per biome (Table S4 / S13b, >= 0.5 ha).
c) Change (%) in the mean forest area per fragment.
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

# --- b, c: per-biome change (forest fragments, Table S13b) --------------------------------------
t = pd.read_csv(f"{root}/outputs/col11/tables/tableS13b_fragments_summary.csv").set_index("biome")
order = ["Pantanal", "Amazon", "Pampa", "Cerrado", "Caatinga", "Atlantic Forest", "Brazil"]
nchg = t.loc[order, "change (%)"]
mchg = 100 * (t.loc[order, "mean forest per fragment 2024 (ha)"] / t.loc[order, "mean forest per fragment 1986 (ha)"] - 1)
for i, (vals, ttl, fmt) in enumerate([(nchg, "b) Number of\nfragments", "{:+.0f}%"),
                                      (mchg, "c) Mean forest area\nper fragment", "{:+.0f}%")]):
    bx = fig.add_axes([0.665 + i * 0.185, 0.17, 0.125, 0.67])
    y = np.arange(len(order))[::-1]
    v = vals.values
    xv = np.sign(v) * np.log10(1 + np.abs(v)) if i == 0 else v
    bx.barh(y, xv, color=[BC[b] for b in order], height=0.68)
    for yy, xx, vv in zip(y, xv, v):
        bx.text(xx + (0.06 if i == 0 else -4) * (1 if xx >= 0 else -1), yy, fmt.format(vv), va="center",
                ha="left" if xx >= 0 else "right", fontsize=6.5, color="#222222")
    bx.axvline(0, color="#444444", lw=0.5)
    if i == 0:
        bx.set_yticks(y); bx.set_yticklabels([b.replace("Atlantic Forest", "Atlantic Forest") for b in order], fontsize=7)
        for tl, b in zip(bx.get_yticklabels(), order):
            tl.set_color(BC[b]); tl.set_fontweight("bold" if b == "Brazil" else "normal")
        bx.set_xlim(0, 3.6); bx.set_xticks(np.log10(1 + np.array([0, 10, 100, 1000])))
        bx.set_xticklabels(["0", "10", "100", "1,000"], fontsize=6.5); bx.set_xlabel("% change (log scale)", fontsize=6.5)
    else:
        bx.set_yticks([]); bx.set_xlim(-135, 10); bx.set_xticks([-100, -50, 0]); bx.tick_params(labelsize=6.5)
        bx.set_xlabel("% change", fontsize=6.5)
    bx.set_ylim(-0.6, len(order) - 0.4)
    for s in ("top", "right"): bx.spines[s].set_visible(False)
    bx.tick_params(width=0.5, length=2)
    fig.text(0.665 + i * 0.185 - (0.07 if i == 0 else 0.0), 0.965, ttl, fontsize=8, fontweight="bold", va="top",
             linespacing=1.0)
fig.text(0.6, 0.004, "Fragments containing forest ≥0.5 ha (Table S4).\n"
         "a) fragments gained or lost per ~10 km cell.", fontsize=5.8, color="#555555", linespacing=1.05, va="bottom")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/box2_fragmentation_hotspots.png", dpi=300)
fig.savefig(f"{out}/box2_fragmentation_hotspots.pdf")
fig.savefig(f"{out}/box2_fragmentation_hotspots_100dpi.png", dpi=100)
print("ok")
