"""Fig. 2, editorial proposal v2: same data as fig2_maps.py, restyled to match Fig. 1 (v5) and Fig. 4.
- Bold driver title with a colour marker above each map (as in Fig. 1).
- Legend titles give the measure only (Distance to edge (m), Patch size (ha), ...), class labels as in Fig. 1.
- 30 m insets sit to the right of each map, under its legend, linked to a locator box.
- Biome borders as thin grey lines, with biome names in panel a only (no separate key map).
- Print-size fonts (>= ~8 pt when the figure is 180 mm wide).
Usage: python3 scripts/py/fig2_maps_v5.py <repo_root> <indir> [outdir]"""
import os, sys, numpy as np, rasterio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import ConnectionPatch, Rectangle, Patch
import matplotlib.patheffects as pe
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette
root, indir = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans"})
UNEXPOSED = "#b9cfa9"   # forest not exposed, muted green
FOREST = os.path.join(indir, "fig2_national_forest_2024.tif")   # optional: % forest per 2 km cell
HAS_FOREST = os.path.exists(FOREST)
# driver: tag, title, legend title, labels (code 1..n), code 1 most severe?
P = {
 "edge": ("a)", "Edge area", "Distance to\nedge (m)",
          ["≤30", "31–60", "61–90", "91–120", "121–150", "151–300", "301–600", "601–1,000"], True),
 "patch": ("b)", "Small-sized patches", "Patch size\n(ha)", ["≤5", "6–10", "11–25", "26–50", "51–100"], True),
 "isolation": ("c)", "Habitat isolation", "Isolation\ndistance (km)", ["0.5–<1", "1–<2", "2–<5", "5–<10", "≥10"], False),
 "fire": ("d)", "Fire frequency", "Number of fires\n(1985–2024)", ["1", "2", "3", "4+"], False),
}
BIOME_NAMES = {1: "Amazon", 2: "Atlantic\nForest", 3: "Pantanal", 4: "Cerrado", 5: "Caatinga", 6: "Pampa"}
XL, YL = (-74.1, -34.6), (-34.0, 5.4)

def colours(drv):
    c = palette(drv, len(P[drv][3]))           # least -> most severe
    return c[::-1] if P[drv][4] else c        # indexed by code-1

def read(path):
    with rasterio.open(path) as r:
        return r.read(), r.bounds

def borders(bio):
    b = np.zeros(bio.shape, bool)
    b[:, 1:] |= bio[:, 1:] != bio[:, :-1]
    b[1:, :] |= bio[1:, :] != bio[:-1, :]
    return b

FW, FH = 17.92, 16.40
fig = plt.figure(figsize=(FW, FH), dpi=100)
cell = {"edge": (0.0, 0.5), "patch": (0.5, 0.5), "isolation": (0.0, 0.0), "fire": (0.5, 0.0)}
labelled = False
for drv, (tag, title, ltitle, labs, sev_first) in P.items():
    cx0, cy0 = cell[drv]
    cols = colours(drv)
    pal = palette(drv, len(labs))
    top = cy0 + 0.49
    # title strip with colour marker (as Fig. 1)
    fig.add_artist(Rectangle((cx0 + 0.02, top - 0.03), 0.006, 0.026, facecolor=pal[-2] if drv != "patch" else "#555555",
                             edgecolor="none", transform=fig.transFigure))
    fig.text(cx0 + 0.032, top - 0.002, f"{tag} {title}", fontsize=30, fontweight="bold", va="top", color="#222222")
    ax = fig.add_axes([cx0 + 0.0, cy0 + 0.01, 0.345, 0.45]); ax.axis("off")
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal")
    a, b = read(os.path.join(indir, f"fig2_national_{drv}_2024.tif")); cls, pct, bio = a
    ext = [b.left, b.right, b.bottom, b.top]
    cmap = ListedColormap(["#ffffff"] + cols); norm = BoundaryNorm(np.arange(-0.5, len(cols) + 1.5), cmap.N)
    show = np.where((cls > 0) & (pct > 0), cls, 0)
    rgba = cmap(norm(show))
    rgba[..., 3] = np.where(show > 0, np.clip(0.25 + pct / 50.0, 0, 1), 0)
    if HAS_FOREST:   # forest not exposed underneath, opacity by forest cover
        (fp,), fb_ = read(FOREST)
        base = np.zeros(fp.shape + (4,)); base[..., :3] = matplotlib.colors.to_rgb(UNEXPOSED)
        base[..., 3] = np.where(fp > 0, 0.08 + 0.42 * fp / 100.0, 0)   # light: max 50% opacity
        ax.imshow(base, extent=[fb_.left, fb_.right, fb_.bottom, fb_.top], interpolation="nearest", zorder=0.9)
    ax.imshow(rgba, extent=ext, interpolation="nearest", zorder=1)
    bs = bio[::10, ::10]                         # coarser biome grid -> smoother borders
    for code in BIOME_NAMES:
        ax.contour((bs == code).astype(float), levels=[0.5], colors="#111111", linewidths=0.75,
                   extent=ext, origin="upper", zorder=2)
    for coll in ax.collections[-len(BIOME_NAMES):]:
        coll.set_path_effects([pe.Stroke(linewidth=2.8, foreground="white"), pe.Normal()])
    ax.contour((bs > 0).astype(float), levels=[0.5], colors="#222222", linewidths=1.0,
               extent=ext, origin="upper", zorder=3)
    if not labelled:
        rows, cc = np.indices(bio.shape)
        offs = {1: (0, 0), 2: (2.5, 1.0), 3: (-1.5, 0), 4: (0, 0), 5: (0.5, 0), 6: (0, 0)}
        for code, nm in BIOME_NAMES.items():
            m = bio == code
            x = ext[0] + (cc[m].mean() + .5) * (ext[1] - ext[0]) / bio.shape[1] + offs[code][0]
            y = ext[3] - (rows[m].mean() + .5) * (ext[3] - ext[2]) / bio.shape[0] + offs[code][1]
            ax.text(x, y, nm, fontsize=15, ha="center", va="center", color="#333333", zorder=4,
                    fontstyle="italic", linespacing=0.9,
                    bbox=dict(facecolor="white", alpha=0.6, edgecolor="none", pad=1))
        labelled = True
    # inset over the Atlantic (lower right of the map)
    ins = os.path.join(indir, f"fig2_inset_{drv}_2024.tif")
    iax = fig.add_axes([cx0 + 0.343, cy0 + 0.03, 0.148, 0.148 * FW / FH / 1.28], zorder=5)
    iax.set_xticks([]); iax.set_yticks([])
    for s in iax.spines.values(): s.set_color("#444444"); s.set_linewidth(1.2)
    ia, ib = read(ins); c = ia[0].astype(float)
    nonforest = c == 255; c[nonforest] = 0
    icmap = ListedColormap([UNEXPOSED] + cols)
    irgba = icmap(BoundaryNorm(np.arange(-0.5, len(cols) + 1.5), icmap.N)(c)); irgba[nonforest] = (1, 1, 1, 1)
    iax.imshow(irgba, extent=[ib.left, ib.right, ib.bottom, ib.top], interpolation="nearest")
    iax.set_title("30 m detail", fontsize=15, pad=4, color="#444444")
    # inset scale bar (5 km)
    latc = (ib.bottom + ib.top) / 2; dkm = 5 / (111.32 * np.cos(np.radians(latc)))
    x0s, y0s = ib.left + 0.06 * (ib.right - ib.left), ib.bottom + 0.07 * (ib.top - ib.bottom)
    iax.plot([x0s, x0s + dkm], [y0s, y0s], color="black", lw=3, solid_capstyle="butt",
             path_effects=[pe.Stroke(linewidth=6, foreground="white"), pe.Normal()])
    iax.text(x0s + dkm / 2, y0s + 0.03 * (ib.top - ib.bottom), "5 km", ha="center", va="bottom", fontsize=14,
             path_effects=[pe.withStroke(linewidth=3, foreground="white")])
    iax.set_xlim(ib.left, ib.right); iax.set_ylim(ib.bottom, ib.top)
    # national scale bar (500 km at 25° S) and north arrow
    dk = 500 / (111.32 * np.cos(np.radians(25)))
    ax.plot([-72.5, -72.5 + dk], [-31.5, -31.5], color="black", lw=3, solid_capstyle="butt")
    for xx in (-72.5, -72.5 + dk): ax.plot([xx, xx], [-31.9, -31.1], color="black", lw=1.5)
    ax.text(-72.5 + dk / 2, -30.8, "500 km", ha="center", va="bottom", fontsize=15)
    ax.annotate("N", xy=(-71.0, -24.0), xytext=(-71.0, -27.6), ha="center", fontsize=16, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.5, mutation_scale=18))
    pad = 0.45
    ax.add_patch(Rectangle((ib.left - pad, ib.bottom - pad), ib.right - ib.left + 2 * pad, ib.top - ib.bottom + 2 * pad,
                           fill=False, edgecolor="#222222", lw=1.6, zorder=6))
    for yy in (0, 1):
        fig.add_artist(ConnectionPatch(xyA=(0, yy), coordsA=iax.transAxes,
                                       xyB=((ib.left + ib.right) / 2, (ib.bottom + ib.top) / 2), coordsB=ax.transData,
                                       color="#666666", lw=0.9, zorder=3))
    # legend (right of the map), most severe on top, plus the inset's unexposed forest
    order = list(range(len(labs)))[::-1] if not sev_first else list(range(len(labs)))
    # continuous legend: swatches stacked without gaps, thin outline, labels beside each class
    lx, ly = cx0 + 0.362, top - 0.05                        # figure fraction, top-left of the legend block
    sw, sh = 0.42 / FW, 0.30 / FH                           # swatch size (in -> fraction)
    fig.text(lx, ly, ltitle, fontsize=19, va="top", ha="left", color="#222222", linespacing=1.0)
    y0 = ly - 0.62 / FH                                     # below the two-line title
    for k, i in enumerate(order):
        yb = y0 - (k + 1) * sh
        fig.add_artist(Rectangle((lx, yb), sw, sh, facecolor=cols[i], edgecolor="none", transform=fig.transFigure))
        fig.text(lx + sw + 0.12 / FW, yb + sh / 2, labs[i], fontsize=17, va="center", ha="left", color="#222222")
    yb_end = y0 - len(order) * sh
    fig.add_artist(Rectangle((lx, yb_end), sw, len(order) * sh, facecolor="none", edgecolor="#777777", lw=0.8,
                             transform=fig.transFigure))
    # forest not exposed: separate swatch below the bar
    yf = yb_end - 0.18 / FH - sh
    fig.add_artist(Rectangle((lx, yf), sw, sh, facecolor=UNEXPOSED, alpha=0.6, edgecolor="#777777", lw=0.8,
                             transform=fig.transFigure))
    fig.text(lx + sw + 0.12 / FW, yf + sh / 2, "forest not\nexposed" if HAS_FOREST else "forest not\nexposed (30 m)",
             fontsize=17, va="center", ha="left", color="#222222")
fig.text(0.5, 0.004, ("National maps (2 km cells): colour = most frequent exposure class, opacity = share of the cell's forest exposed; "
                      "green underneath = forest cover in the cell, opacity = % forest.") if HAS_FOREST else
         "National maps: 2 km cells coloured by the most frequent class; opacity increases with the share of the cell's forest exposed.",
         ha="center", fontsize=15, color="#555555")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/fig2_maps_v5.png", dpi=100)
fig.savefig(f"{out}/fig2_maps_v2_300dpi.png", dpi=300)
fig.savefig(f"{out}/fig2_maps_v5.pdf", dpi=300)
print("ok")
