"""Box 1, Figure 1: fragmentation of Brazil's forests, 1986-2024 (150 x 156 mm, inside the Box at 100%).
Fragments containing forest (>= 0.5 ha, as Table S4) per 0.09 deg (~10 km, ~100 km2) cell, from
lsmetrics/COL11_FOR_PAPER/05_grid_density.py (data/raw/col11/fragments/fragments_forest_grid10km.csv); each fragment
counts once, split among the cells it covers by area, so the cells sum to the Brazil totals (1,613,438 in 1986;
2,283,012 in 2024).
a, b) fragments per cell in 1986 and 2024 (viridis, 1-5 ... >=300; cells with <1 fragment, i.e. a share of a large continuous fragment, pale green);
c) change 1986-2024 (classes as in the text), with the 2 km forest layer of Fig. 3 where the change is within +-5;
   d) 30 m detail of the 0.45 deg window with the largest gain (central Maranhao; one colour per fragment);
   marginal strips sum the fragments gained and lost per ~1 deg band of longitude and latitude; scale bar and north arrow as Fig. 3.
Fonts as Figs. 2-3 (titles 12.5 pt bold with a marker, legends 7.5 pt, biome names 6.3 pt).
Usage: python3 scripts/py/box1_fragmentation_v2.py <repo_root> <fragments_forest_grid10km.csv> <fig2_rasters_dir> [outdir]"""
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

FW, FH = 150, 156                                            # mm: fits inside the Box at 100% (fonts as Figs. 2-5)
fig = plt.figure(figsize=(FW * MM, FH * MM), dpi=300)
Y0 = -62                                                     # row 3 (bars) removed: shift the layout down
def mm_axes(x, y, w, h):                                      # position in mm from bottom-left
    return fig.add_axes([x / FW, (y + Y0) / FH, w / FW, h / FH])
def mm_text(x, y, s, **k):
    return fig.text(x / FW, (y + Y0) / FH, s, **k)
# print sizes measured on Figs. 2 and 3 (30/20/18/15 pt at 457 mm -> 190 mm): titles 12.5 pt bold with a marker,
# legend 7.5 pt (title 8), axis labels 8.3 pt, biome names 6.3 pt italic, notes 7.5 pt
TT, LG, LGT, TK, BN, NOTE = 12.5, 7.5, 8, 8.3, 6.3, 7.5
def title(x, y, s):
    fig.add_artist(Rectangle(((x + 0.3) / FW, (y + Y0 - 4.6) / FH), 1.1 / FW, 4.4 / FH, facecolor="#555555", lw=0,
                             transform=fig.transFigure))
    mm_text(x + 2.4, y, s, fontsize=TT, fontweight="bold", va="top", color="#222222")

# ---------------------------------------------------------------- a) map (top)
ax = mm_axes(1, 71, 98, 76); ax.axis("off")              # map c, room left below and right for the marginal strips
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
# scale bar (500 km at 25 deg S) and north arrow, as Fig. 3 (sizes x 0.416, the print scale of Fig. 3)
dk = 500 / (111.32 * np.cos(np.radians(25)))
ax.plot([-72.5, -72.5 + dk], [-31.5, -31.5], color="black", lw=1.25, solid_capstyle="butt")
for xx in (-72.5, -72.5 + dk): ax.plot([xx, xx], [-31.9, -31.1], color="black", lw=0.62)
ax.text(-72.5 + dk / 2, -30.8, "500 km", ha="center", va="bottom", fontsize=6.2)
ax.annotate("N", xy=(-71.0, -24.0), xytext=(-71.0, -27.6), ha="center", fontsize=6.7, fontweight="bold",
            arrowprops=dict(arrowstyle="-|>", color="black", lw=0.62, mutation_scale=7.5))
# marginal strips: fragments gained (up/right) and lost (down/left) summed by ~1 deg band of longitude / latitude
GAINC, LOSSC = "#d7301f", "#3b6ea8"
gp, lp = np.where(d > 0, d, 0), np.where(d < 0, -d, 0)
lon = T2.c + (np.arange(gp.shape[1]) + 0.5) * T2.a * AGG; lat = T2.f + (np.arange(gp.shape[0]) + 0.5) * T2.e * AGG
sm = lambda v: np.convolve(v, np.ones(11) / 11, mode="same") / 1e3        # 11 cells ~ 1 deg; thousands
gx, lx, gy, ly = sm(gp.sum(0)), sm(lp.sum(0)), sm(gp.sum(1)), sm(lp.sum(1))
vmax = max(gx.max(), lx.max(), gy.max(), ly.max()) * 1.05
pos = ax.get_position(); fw_, fh_ = fig.get_size_inches()
side = min(pos.width * fw_, pos.height * fh_)                             # the map is square (equal aspect)
mx0 = pos.x0 + (pos.width - side / fw_) / 2; mw = side / fw_
sx = fig.add_axes([mx0, (63 + Y0) / FH, mw, 7 / FH])                       # longitude strip under the map
sx.fill_between(lon, 0, gx, color=GAINC, alpha=0.75, lw=0); sx.fill_between(lon, 0, -lx, color=LOSSC, alpha=0.75, lw=0)
sx.set_xlim(-74.1, -34.6); sx.set_ylim(-vmax, vmax)
sy = fig.add_axes([mx0 + mw + 0.8 / FW, pos.y0, 7 / FW, pos.height])        # latitude strip right of the map
sy.fill_betweenx(lat, 0, gy, color=GAINC, alpha=0.75, lw=0); sy.fill_betweenx(lat, 0, -ly, color=LOSSC, alpha=0.75, lw=0)
sy.set_ylim(-34.0, 5.4); sy.set_xlim(-vmax, vmax)
for a in (sx, sy):
    a.axis("off")
sx.axhline(0, color="#888888", lw=0.4); sy.axvline(0, color="#888888", lw=0.4)
sx.text(-73.8, vmax * 0.25, "gained", color=GAINC, fontsize=BN, va="bottom", ha="left")
sx.text(-73.8, -vmax * 0.25, "lost", color=LOSSC, fontsize=BN, va="top", ha="left")
print(f"strip peak {vmax:.1f} thousand fragments per 1 deg band")
title(1, 153, "c) Forest fragments change, 1986–2024")
hand = [Patch(facecolor=COL[i], edgecolor="#999999", lw=0.3) for i in range(8, 1, -1) if i != 4]
hand.insert(4, Patch(facecolor=UNEXPOSED, alpha=0.6, edgecolor="#999999", lw=0.3))
lg = fig.legend(hand, ["gained >100", "gained 50–100", "gained 20–50", "gained 5–20", "stable (−5 to +5)",
                       "lost 5–20", "lost >20"], title="Change in fragments\nper cell (~100 km²)", title_fontsize=LGT,
                loc="upper left", bbox_to_anchor=(103 / FW, (140 + Y0) / FH), frameon=False, fontsize=LG,
                handlelength=1.4, handleheight=1.1, labelspacing=0.35, borderaxespad=0)
lg._legend_box.align = "left"
# ---------------------------------------------------------------- a, b) fragment density 1986 and 2024 (row 1)
# forest cells on the 0.09 deg grid: mean 2024 forest cover of the 5 x 5 cells of 2 km >= 20% (1986 uses the same mask)
_fp = np.nan_to_num(fp[:h, :w]); forest_cell = _fp.reshape(h // AGG, AGG, w // AGG, AGG).mean(axis=(1, 3)) >= 20
DB = [1e-6, 1, 5, 15, 30, 60, 120, 200, 300]                  # fragments per cell; ceiling raised to >=300 (max ~400)
_vc = matplotlib.colormaps["viridis_r"](np.linspace(0.06, 1.0, 8))[:, :3]
_vw = np.array([0.45, 0.7, 0.9, 1, 1, 1, 1, 1])[:, None]                    # soften the lowest classes toward white
DCOL = [None, "#dfe8d3"] + [matplotlib.colors.to_hex(c) for c in (1 - _vw) + _vw * _vc]
DLAB = ["<1 (part of a\nlarge fragment)", "1–5", "5–15", "15–30", "30–60", "60–120", "120–200", "200–300", "≥300"]
for k, (nn, yr) in enumerate(((n0, 1986), (n1, 2024))):
    dx = mm_axes(1 + k * 50, 158, 48, 45); dx.axis("off")
    c = np.digitize(nn, DB)
    c[(c == 1) & ~forest_cell] = 0          # <1 shown only where the cell is forest (>= 20% cover, 2 km layer of Fig. 3)
    if yr == 1986:   # the CSV rounds shares to 4 decimals: cells of the >2 million km2 Amazon fragment of 1986 read 0.0000;
        c[(nn == 0) & (n1 > 0) & forest_cell] = 1   # cells with fragments in 2024 had forest in 1986 (interim; 05_grid_density now keeps 8 decimals)                                  # 0: <0.5 (no fragment), 1..6
    rgba = ListedColormap(["#ffffff"] + DCOL[1:])(c)
    rgba[..., 3] = np.where(c > 0, 1, 0)                     # <1: share of a large continuous fragment (pale green)
    dx.imshow(base, extent=[fb.left, fb.right, fb.bottom, fb.top], interpolation="nearest", zorder=0.9, alpha=0)
    dx.imshow(rgba, extent=ext, interpolation="nearest", zorder=1)
    for code in range(1, 7):
        cs = dx.contour((bs == code).astype(float), levels=[0.5], colors="#222222", linewidths=0.35, extent=ebs,
                        origin="upper", zorder=2)
    dx.set_xlim(-74.1, -34.6); dx.set_ylim(-34.0, 5.4); dx.set_aspect("equal")
    dkm = 500 / (111.32 * np.cos(np.radians(25)))            # scale bar and north arrow, same print size as map c
    dx.plot([-72.5, -72.5 + dkm], [-31.5, -31.5], color="black", lw=1.25, solid_capstyle="butt")
    for xx in (-72.5, -72.5 + dkm): dx.plot([xx, xx], [-32.1, -30.9], color="black", lw=0.62)
    dx.text(-72.5 + dkm / 2, -30.4, "500 km", ha="center", va="bottom", fontsize=6.2)
    dx.annotate("N", xy=(-71.0, -21.0), xytext=(-71.0, -27.0), ha="center", fontsize=6.7, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="black", lw=0.62, mutation_scale=7.5))
    tot = nn.sum()
    mm_text(3.4 + k * 50, FH - 8 - Y0, f"{'ab'[k]}) {yr}", fontsize=10, fontweight="bold", va="top", color="#222222")
    mm_text(3.4 + k * 50, FH - 12.6 - Y0, f"Brazil: {tot / 1e6:.2f} million fragments", fontsize=NOTE, color="#333333", va="top")
# ---------------------------------------------------------------- d) 30 m zoom on the largest gain (right column)
# 0.45 x 0.45 deg window (5 x 5 cells) with the largest gain in fragments containing forest (central Maranhao);
# fragment IDs and native classes clipped at 30 m by lsmetrics/COL11_FOR_PAPER/06_zoom_clip.sh
ZW, ZN, ZE, ZS = -44.958, -4.392, -44.508, -4.842
zdir = os.path.join(root, "data/raw/col11/fragments/zoom")
if os.path.isdir(zdir):
    ax.add_patch(Rectangle((ZW - 0.5, ZS - 0.5), ZE - ZW + 1, ZN - ZS + 1, fill=False, edgecolor="black", lw=0.8, zorder=4))
    ax.text(ZE + 0.9, ZN + 0.4, "d", fontsize=7.5, fontweight="bold", ha="left", va="bottom", zorder=4,
            path_effects=[pe.withStroke(linewidth=1.8, foreground="white")])
    title(103, 101, "d) 30 m detail")
    rng = np.random.default_rng(7)
    shades = [matplotlib.colors.to_rgb(c) for c in ("#1f6f5c", "#2a9d6e", "#5bbf6a", "#9ad26a", "#3f8f8a", "#7cc49a")]
    for k, yr in enumerate((1986, 2024)):
        ids = rasterio.open(f"{zdir}/fragment_raw_id_{yr}_zoom.tif").read(1)
        nat = rasterio.open(f"{zdir}/native_{yr}_zoom.tif").read(1)
        v = ids > 0
        u, inv, cnt = np.unique(ids[v], return_inverse=True, return_counts=True)
        hasf = np.bincount(inv, weights=np.isin(nat[v], [3, 5, 6, 49])) > 0
        keep = hasf & (cnt >= 6)                                   # >= 0.5 ha (30 m pixels ~ 900 m2), as Table S4
        hsv = np.column_stack([rng.random(len(u)), rng.uniform(0.55, 0.9, len(u)), rng.uniform(0.6, 0.92, len(u))])
        col = matplotlib.colors.hsv_to_rgb(hsv)                  # one random colour per fragment ID
        img = np.ones(ids.shape + (3,)); pix = np.where(keep[inv][:, None], col[inv], 1.0)
        img[v] = pix
        zx = mm_axes(103 + k * 24, 66, 22, 22)
        zx.imshow(img, interpolation="nearest"); zx.set_xticks([]); zx.set_yticks([])
        for sp in zx.spines.values(): sp.set_linewidth(0.6); sp.set_color("#222222")
        mm_text(103 + k * 24, 94, f"{yr}", fontsize=LG, fontweight="bold", va="top")
        mm_text(103 + k * 24, 90.6, f"{keep.sum():,} fragments", fontsize=BN + 0.4, va="top", color="#333333")
    dk50 = 10 / (111.32 * np.cos(np.radians(4.6))) / (ZE - ZW) * 22      # 10 km in mm
    fig.add_artist(matplotlib.lines.Line2D([103 / FW, (103 + dk50) / FW], [(63.6 + Y0) / FH] * 2, color="black", lw=1.25,
                                           solid_capstyle="butt"))
    mm_text(103 + dk50 + 1, 63.6, "10 km", fontsize=6.2, va="center")
title(1, FH - 1 - Y0, "Forest fragments per cell, 1986 and 2024")
lgd = fig.legend([Patch(facecolor=DCOL[i + 1], edgecolor="#999999", lw=0.3) for i in range(8, -1, -1)], DLAB[::-1],
                 title="Fragments per cell\n(~100 km²)", title_fontsize=LGT, loc="upper left", bbox_to_anchor=(103 / FW, (205 + Y0) / FH),
                 frameon=False, fontsize=LG, handlelength=1.4, handleheight=1.1, labelspacing=0.35, borderaxespad=0)
lgd._legend_box.align = "left"
for yy in (156 + Y0,):
    fig.add_artist(matplotlib.lines.Line2D([1 / FW, 149 / FW], [yy / FH, yy / FH], color="#cccccc", lw=0.5))

os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/box1_fragmentation_v2.png", dpi=300)
fig.savefig(f"{out}/box1_fragmentation_v2.pdf")
fig.savefig(f"{out}/box1_fragmentation_v2_100dpi.png", dpi=100)
print("ok")
