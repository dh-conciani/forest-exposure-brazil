"""Box 2 (draft): where fragmentation grew, 1986-2024.
a) Map of the change in the number of fragments containing forest (>= 0.5 ha, as Table S4) per ~10 km cell
   (0.09 deg, 5 x 5 cells of the Fig. 2 grid), from lsmetrics/COL11_FOR_PAPER/05_grid_density.py
   (results/fragments_forest_grid10km.csv; each fragment adds 1 in total, split among the cells it covers by area,
   so the cells sum to the Brazil totals: 1,613,438 in 1986 and 2,283,012 in 2024).
b) Number of fragments containing forest per biome, 1986 vs 2024 (paired bars), absolute and % change (Table S4 / S13b, >= 0.5 ha).
c) Mean forest area per fragment, 1986 vs 2024 (paired bars), absolute and % change.
Print size 150 x 158 mm (inside the Box at 100%); fonts as Figs. 2-5: titles 8.5 pt bold, labels 7-7.5 pt: map on top, paired bars (1986 light, 2024 dark; linear axis) below.
Usage: python3 scripts/py/box2_fragmentation_hotspots.py <repo_root> <fragments_forest_grid10km.csv> <fig2_rasters_dir> [outdir]"""
import os, sys, numpy as np, pandas as pd, rasterio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch, Rectangle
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

FW, FH = 150, 218                                            # mm: fits inside the Box at 100% (fonts as Figs. 2-5)
fig = plt.figure(figsize=(FW * MM, FH * MM), dpi=300)
def mm_axes(x, y, w, h):                                      # position in mm from bottom-left
    return fig.add_axes([x / FW, y / FH, w / FW, h / FH])
def mm_text(x, y, s, **k):
    return fig.text(x / FW, y / FH, s, **k)
# print sizes measured on Figs. 2 and 3 (30/20/18/15 pt at 457 mm -> 190 mm): titles 12.5 pt bold with a marker,
# legend 7.5 pt (title 8), axis labels 8.3 pt, biome names 6.3 pt italic, notes 7.5 pt
TT, LG, LGT, TK, BN, NOTE = 12.5, 7.5, 8, 8.3, 6.3, 7.5
def title(x, y, s):
    fig.add_artist(Rectangle(((x + 0.3) / FW, (y - 4.6) / FH), 1.1 / FW, 4.4 / FH, facecolor="#555555", lw=0,
                             transform=fig.transFigure))
    mm_text(x + 2.4, y, s, fontsize=TT, fontweight="bold", va="top", color="#222222")

# ---------------------------------------------------------------- a) map (top)
ax = mm_axes(1, 64, 98, 83); ax.axis("off")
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
ax.imshow(rgba, zorder=1, extent=ext, interpolation="nearest")
bs = bio[::10, ::10]; ebs = [T2.c, T2.c + W * T2.a, T2.f + H * T2.e, T2.f]
for code in range(1, 7):
    cs = ax.contour((bs == code).astype(float), levels=[0.5], colors="#222222", linewidths=0.5, extent=ebs,
                    origin="upper", zorder=2)
    cs.set_path_effects([pe.Stroke(linewidth=1.6, foreground="white"), pe.Normal()])
ax.set_xlim(-74.1, -34.6); ax.set_ylim(-34.0, 5.4); ax.set_aspect("equal")
NAMES = {"Amazon": (-63, -4), "Caatinga": (-40.5, -8), "Cerrado": (-48, -13.5), "Pantanal": (-60.5, -19),
         "Atlantic\nForest": (-44.5, -21.5), "Pampa": (-55, -31.5)}
for k, (x, y) in NAMES.items():
    ax.text(x, y, k, fontsize=BN, style="italic", ha="center", va="center", color="#222222", linespacing=0.9,
            path_effects=[pe.withStroke(linewidth=1.8, foreground="white")], zorder=3)
title(1, 153, "c) Change, 1986–2024")
hand = [Patch(facecolor=COL[i], edgecolor="#999999", lw=0.3) for i in range(8, 1, -1) if i != 4]
hand.insert(4, Patch(facecolor=UNEXPOSED, alpha=0.6, edgecolor="#999999", lw=0.3))
lg = fig.legend(hand, ["gained >100", "gained 50–100", "gained 20–50", "gained 5–20", "stable (−5 to +5)",
                       "lost 5–20", "lost >20"], title="Change in fragments\nper cell (~100 km²)", title_fontsize=LGT,
                loc="upper left", bbox_to_anchor=(103 / FW, 140 / FH), frameon=False, fontsize=LG,
                handlelength=1.4, handleheight=1.1, labelspacing=0.35, borderaxespad=0)
lg._legend_box.align = "left"
mm_text(103, 88, f"Cells gaining >50 fragments\n({(d[occ] > 50).mean():.0%} of cells with forest) hold\n" f"{d[d > 50].sum() / gain:.0%} of all fragments gained.", fontsize=NOTE, color="#333333", va="top",
        linespacing=1.15)

# ---------------------------------------------------------------- a, b) fragment density 1986 and 2024 (row 1)
DB = [1e-6, 1, 10, 25, 50, 100, 200]                         # fragments per cell; <1 = only part of a fragment (split by area); max 399
_cv = matplotlib.colormaps["cividis_r"](np.linspace(0.02, 0.92, 7))[:, :3]
_w = np.array([0.15, 0.3, 0.45, 0.62, 0.8, 0.93, 1.0])[:, None]   # low classes faded toward white (no loud yellow)
DCOL = [None] + [matplotlib.colors.to_hex(c) for c in (1 - _w) * 1.0 + _w * _cv]   # cividis: no biome hue
DLAB = ["<1", "1–10", "10–25", "25–50", "50–100", "100–200", "≥200"]
for k, (nn, yr) in enumerate(((n0, 1986), (n1, 2024))):
    dx = mm_axes(1 + k * 50, 158, 48, 45); dx.axis("off")
    c = np.digitize(nn, DB)                                  # 0: <0.5 (no fragment), 1..6
    rgba = ListedColormap(["#ffffff"] + DCOL[1:])(c)
    rgba[..., 3] = np.where(c > 0, 1, 0)
    dx.imshow(base, extent=[fb.left, fb.right, fb.bottom, fb.top], interpolation="nearest", zorder=0.9, alpha=0)
    dx.imshow(rgba, extent=ext, interpolation="nearest", zorder=1)
    for code in range(1, 7):
        cs = dx.contour((bs == code).astype(float), levels=[0.5], colors="#222222", linewidths=0.35, extent=ebs,
                        origin="upper", zorder=2)
    dx.set_xlim(-74.1, -34.6); dx.set_ylim(-34.0, 5.4); dx.set_aspect("equal")
    tot = nn.sum()
    title(1 + k * 50, FH - 1, f"{'ab'[k]}) {yr}")
    mm_text(3.4 + k * 50, FH - 7.5, f"Brazil: {tot / 1e6:.2f} million fragments", fontsize=NOTE, color="#333333", va="top")
lgd = fig.legend([Patch(facecolor=DCOL[i + 1], edgecolor="#999999", lw=0.3) for i in range(6, -1, -1)], DLAB[::-1],
                 title="Fragments per cell\n(~100 km²)", title_fontsize=LGT, loc="upper left", bbox_to_anchor=(103 / FW, 205 / FH),
                 frameon=False, fontsize=LG, handlelength=1.4, handleheight=1.1, labelspacing=0.35, borderaxespad=0)
lgd._legend_box.align = "left"
for yy in (156, 62.5):
    fig.add_artist(matplotlib.lines.Line2D([1 / FW, 149 / FW], [yy / FH, yy / FH], color="#cccccc", lw=0.5))

# ---------------------------------------------------------------- b, c) paired bars per biome (linear)
t = pd.read_csv(f"{root}/outputs/col11/tables/tableS13b_fragments_summary.csv").set_index("biome")
order = ["Atlantic Forest", "Cerrado", "Amazon", "Pampa", "Caatinga", "Pantanal"]
PAN = [("d) Number of fragments", "forest fragments 1986 (thousand)",
        "forest fragments 2024 (thousand)", lambda v: f"{v:+.2f}M" if abs(v) >= 0.01 else f"{v:+.3f}M", 1000),
       ("e) Mean fragment size", "mean forest per fragment 1986 (ha)",
        "mean forest per fragment 2024 (ha)", lambda v: f"{v:+,.0f} ha", 1)]
BH = 0.36
for i, (ttl, c0, c1, fmt, div) in enumerate(PAN):
    x0 = 24 if i == 0 else 101
    bx = mm_axes(x0, 12, 44 if i == 0 else 46, 35)
    y = np.arange(len(order))[::-1]
    v0 = t.loc[order, c0].values / div; v1 = t.loc[order, c1].values / div
    xmax = max(v0.max(), v1.max())
    for yy, bm, a0, a1 in zip(y, order, v0, v1):
        bx.barh(yy + BH / 2, a0, height=BH, color=BC[bm], alpha=0.35, lw=0)
        bx.barh(yy - BH / 2, a1, height=BH, color=BC[bm], lw=0)
        pct = t.loc[bm, "change (%)"] if i == 0 else 100 * (a1 / a0 - 1)
        bx.text(max(a0, a1) + xmax * 0.025, yy, f"{fmt(a1 - a0)} ({pct:+.0f}%)", va="center", ha="left",
                fontsize=NOTE, color="#222222")
    bx.set_yticks(y); bx.set_yticklabels([o.replace("Atlantic Forest", "Atlantic Forest") for o in order], fontsize=TK)
    for tl, bm in zip(bx.get_yticklabels(), order):
        tl.set_color(BC[bm])
    bx.set_xlim(0, xmax * (1.42 if i == 0 else 1.75)); bx.set_ylim(-0.6, len(order) - 0.4)
    bx.set_xticks([v for v in matplotlib.ticker.MaxNLocator(5 if i == 0 else 3, steps=[1, 2, 5, 10]).tick_values(0, xmax) if v <= xmax * 1.05])
    bx.spines["bottom"].set_bounds(0, xmax * 1.05)
    bx.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _, i=i: f"{v:,.1f}" if i == 0 else f"{v:,.0f}"))
    bx.tick_params(axis="x", labelsize=TK, width=0.5, length=2)
    bx.set_xlabel("million fragments" if i == 0 else "ha per fragment", fontsize=TK, labelpad=2); bx.tick_params(axis="y", length=0)
    for s_ in ("top", "right"): bx.spines[s_].set_visible(False)
    bx.grid(axis="x", color="#e8e8e8", lw=0.4); bx.set_axisbelow(True)
    title(1 if i == 0 else 77, 59.5, ttl)
    b0, b1 = t.loc["Brazil", c0], t.loc["Brazil", c1]
    b0, b1 = b0 / div, b1 / div
    bf = (lambda v: f"{v:.2f}M") if i == 0 else (lambda v: f"{v:,.0f} ha")
    mm_text(3.4 if i == 0 else 79.4, 53, f"Brazil: {bf(b0)} (1986) → {bf(b1)} (2024); {fmt(b1 - b0)} "
            f"({100 * (b1 / b0 - 1):+.0f}%)", fontsize=NOTE, color="#333333", va="top")
fig.legend([Patch(facecolor="#555555", alpha=0.35, lw=0), Patch(facecolor="#555555", lw=0)], ["1986", "2024"],
           loc="lower right", bbox_to_anchor=(1 - 1 / FW, 64.5 / FH), ncol=2, frameon=False, fontsize=LG,
           handlelength=1.4, columnspacing=1.2, borderaxespad=0)
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/box1_fragmentation_v2.png", dpi=300)
fig.savefig(f"{out}/box1_fragmentation_v2.pdf")
fig.savefig(f"{out}/box1_fragmentation_v2_100dpi.png", dpi=100)
print("ok")
