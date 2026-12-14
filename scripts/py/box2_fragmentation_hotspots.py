"""Box 2 (draft): where fragmentation grew, 1986-2024.
a) Map of the change in the number of native-vegetation fragments (>= 0.5 ha) per ~10 km cell (5 x 5 cells of the
   2 km grid of Fig. 2), from gee/col11/fig2_maps/fig2_maps.py export_fragments (bands n_1986, n_2024; each
   fragment adds 1 in total, split among the cells it covers). Cells are classed by percentiles of the change,
   so the map shows where fragmentation concentrated (hotspots = top 10% of cells with an increase).
b) Change (%) in the number of fragments containing forest, 1986-2024, per biome (Table S4 / S13b, >= 0.5 ha).
c) Change (%) in the mean forest area per fragment.
Print size 190 x 105 mm.
Usage: python3 scripts/py/box2_fragmentation_hotspots.py <repo_root> <density_tif> <fig2_rasters_dir> [outdir]"""
import os, sys, numpy as np, pandas as pd, rasterio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import BIOME_COLORS as BC, MM
root, dens_tif, indir = sys.argv[1:4]
out = sys.argv[4] if len(sys.argv) > 4 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "axes.linewidth": 0.5})
AGG = 5

# --- align the density grid to the Fig. 2 grid (biome band) -------------------------------------
with rasterio.open(os.path.join(indir, "fig2_national_edge_2024.tif")) as r:
    bio = r.read(3); T2 = r.transform
with rasterio.open(dens_tif) as r:
    n0, n1 = r.read().astype("f8"); TD = r.transform
dc = int(round((T2.c - TD.c) / TD.a)); dr = int(round((T2.f - TD.f) / TD.e))   # offsets in cells
H, W = bio.shape
A0 = np.zeros((H, W)); A1 = np.zeros((H, W))
for A, n in ((A0, n0), (A1, n1)):
    r0, c0 = max(0, -dr), max(0, -dc)
    rr = min(H, n.shape[0] - dr) - r0; cc = min(W, n.shape[1] - dc) - c0
    A[r0:r0 + rr, c0:c0 + cc] = n[r0 + dr:r0 + dr + rr, c0 + dc:c0 + dc + cc]
A0 = np.nan_to_num(A0); A1 = np.nan_to_num(A1)
inb = bio > 0
# --- aggregate to ~10 km ------------------------------------------------------------------------
h, w = H // AGG * AGG, W // AGG * AGG
agg = lambda a: a[:h, :w].reshape(h // AGG, AGG, w // AGG, AGG).sum(axis=(1, 3))
d = agg((A1 - A0) * inb); occ = agg(((A0 + A1) > 0) & inb) > 0; inside = agg(inb) > 0
# --- classes ------------------------------------------------------------------------------------
pos = d[occ & (d > 0)]; neg = d[occ & (d < 0)]
qp = np.percentile(pos, [50, 75, 90, 97.5]); qn = np.percentile(neg, 50)
eps = np.percentile(np.abs(d[occ & (d != 0)]), 10)          # smallest 10% of changes = "little change"
cls = np.zeros(d.shape, int)                                 # 0 outside / no native fragments
cls[inside] = 1                                              # no fragments
cls[occ & (d <= qn)] = 2                                     # strong decrease
cls[occ & (d > qn) & (d < -eps)] = 3                         # decrease
cls[occ & (np.abs(d) <= eps)] = 4                            # little change
cls[occ & (d > eps) & (d <= qp[1])] = 5                      # increase (bottom 75% of increases)
cls[occ & (d > qp[1]) & (d <= qp[2])] = 6                    # 75-90th
cls[occ & (d > qp[2]) & (d <= qp[3])] = 7                    # hotspot 90-97.5th
cls[occ & (d > qp[3])] = 8                                   # hotspot >97.5th
COL = ["#ffffff", "#f4f4f4", "#3b6ea8", "#9cbad8", "#e6e6e6", "#fde0a2", "#f6a04d", "#d7301f", "#7f0000"]
LAB = [None, None, "strong decrease", "decrease", "little change", "increase", "high increase",
       "hotspot (top 10%)", "hotspot (top 2.5%)"]
# share of the national net increase in the hotspot cells
tot = d[occ].sum(); hot = d[cls >= 7].sum()
print(f"cells with fragments: {occ.sum()}, increase: {(d[occ] > 0).mean():.1%}, hotspot cells hold "
      f"{hot / d[occ & (d > 0)].sum():.1%} of the gross increase")

fig = plt.figure(figsize=(190 * MM, 105 * MM), dpi=300)
ax = fig.add_axes([0.0, 0.02, 0.56, 0.9]); ax.axis("off")
ext = [T2.c, T2.c + w * T2.a, T2.f + h * T2.e, T2.f]
ax.imshow(cls, cmap=ListedColormap(COL), norm=BoundaryNorm(np.arange(-0.5, 9.5), 9), extent=ext,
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
hand = [Patch(facecolor=COL[i], edgecolor="#999999", lw=0.3) for i in range(8, 1, -1)]
ax.legend(hand, LAB[8:1:-1], loc="lower left", bbox_to_anchor=(0.0, 0.02), frameon=False, fontsize=6.5,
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
fig.text(0.6, 0.004, "a) native-vegetation fragments ≥0.5 ha, ~10 km cells;\nclasses are percentiles of the change.\n"
         "b, c) fragments containing forest ≥0.5 ha (Table S4).", fontsize=5.8, color="#555555", linespacing=1.05, va="bottom")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/box2_fragmentation_hotspots.png", dpi=300)
fig.savefig(f"{out}/box2_fragmentation_hotspots.pdf")
fig.savefig(f"{out}/box2_fragmentation_hotspots_100dpi.png", dpi=100)
print("ok")
