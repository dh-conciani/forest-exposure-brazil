"""Fig. 2 (revised): forest exposure to the four drivers in 2024 (MapBiomas Col. 11).
Same layout as the submitted figure (four national maps with a 30 m inset each, biome key
map), with the sequential RdPu scale used in Figs. 1 and 4 (darker = more severe) and the
Col. 11 thresholds. Inputs: GeoTIFFs from gee/col11/fig2_maps/fig2_maps.py in <indir>.
Usage: python3 scripts/py/fig2_maps.py <repo_root> <indir>"""
import os, sys, numpy as np, rasterio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import ConnectionPatch, Rectangle
root, indir = sys.argv[1], sys.argv[2]; out = f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans"})
RdPu = ["#fde0dd", "#fcc5c0", "#fa9fb5", "#f768a1", "#dd3497", "#ae017e", "#7a0177", "#49006a"]

def ramp(n):                       # n colours, light -> dark
    idx = np.linspace(1, len(RdPu) - 1, n).round().astype(int)
    return [RdPu[i] for i in idx]

P = {  # driver: panel, title, class labels (code 1..n), severity order (True = code 1 most severe)
 "edge": ("a)", "Edge area", ["≤30", "31–60", "61–90", "91–120", "121–150", "151–300", "301–600", "601–1,000"], True, "m"),
 "patch": ("b)", "Small-sized\npatches", ["≤5", "5–10", "10–25", "25–50", "50–100"], True, "ha"),
 "isolation": ("c)", "Habitat\nisolation", ["0.5–1", "1–2", "2–5", "5–10", "≥10"], False, "km"),
 "fire": ("d)", "Fire\nfrequency", ["1", "2", "3", "4+"], False, "fires"),
}

def colours(drv):
    labs, sev_first = P[drv][2], P[drv][3]
    c = ramp(len(labs))
    return c[::-1] if sev_first else c   # list indexed by code-1

def read(path):
    with rasterio.open(path) as r:
        return r.read(), r.bounds

def class_rgba(cls, drv, mask_val=None):
    cols = colours(drv)
    cmap = ListedColormap(["#ffffff"] + cols)
    return cmap, BoundaryNorm(np.arange(-0.5, len(cols) + 1.5), cmap.N)

FW, FH = 17.92, 16.40            # original 1792 x 1640 px at 100 dpi
fig = plt.figure(figsize=(FW, FH), dpi=100)
pos = {"edge": (0.13, 0.50), "patch": (0.52, 0.50), "isolation": (0.13, 0.08), "fire": (0.52, 0.08)}
inset_pos = {"edge": (0.02, 0.53), "patch": (0.81, 0.53), "isolation": (0.02, 0.11), "fire": (0.81, 0.11)}
MW, MH, IW, IH = 0.30, 0.40, 0.17, 0.155

biome_edges = None
for drv, (tag, title, labs, sev_first, unit) in P.items():
    nat = os.path.join(indir, f"fig2_national_{drv}_2024.tif")
    ax = fig.add_axes([*pos[drv], MW, MH]); ax.axis("off")
    if os.path.exists(nat):
        a, b = read(nat); cls, pct, bio = a
        ext = [b.left, b.right, b.bottom, b.top]
        cmap, norm = class_rgba(cls, drv)
        show = np.where((cls > 0) & (pct > 0), cls, 0)
        rgba = cmap(norm(show))
        # opacity follows the share of the cell's forest that is exposed (1% -> faint, >=50% -> solid)
        rgba[..., 3] = np.where(show > 0, np.clip(0.25 + pct / 50.0, 0, 1), 0)
        ax.imshow(rgba, extent=ext, interpolation="nearest")
        ax.contour(np.where(bio == 0, 0, bio).astype(float), levels=np.arange(0.5, 7),
                   colors="black", linewidths=0.6, extent=ext, origin="upper")
        ax.set_xlim(-74.1, -34.6); ax.set_ylim(-34.0, 5.4)
        if biome_edges is None: biome_edges = (bio, ext)
    else:
        ax.text(0.5, 0.5, f"{drv}: national raster pending", ha="center", transform=ax.transAxes,
                color="#999999", fontsize=14)
        ax.set_xlim(-74.1, -34.6); ax.set_ylim(-34.0, 5.4)
    fig.text(0.02 if drv in ("edge", "isolation") else 0.93,
             pos[drv][1] + 0.215, tag, fontsize=40)
    # legend (discrete colour bar)
    cols = colours(drv)
    left = drv in ("edge", "isolation")
    lx = pos[drv][0] + MW + 0.008 if left else pos[drv][0] + 0.01
    ly = pos[drv][1] + 0.01
    lax = fig.add_axes([lx, ly, 0.014, 0.15])
    lax.imshow(np.arange(len(cols))[::-1, None], cmap=ListedColormap(cols[::-1][::-1]), aspect="auto")
    lax.set_xticks([])
    lax.yaxis.tick_right()
    lax.set_yticks(range(len(cols))); lax.set_yticklabels(labs[::-1], fontsize=12)
    for s in lax.spines.values(): s.set_visible(False)
    lax.tick_params(length=0)
    lax.set_title(f"{title}\n({unit})", fontsize=15, loc="left", pad=8)
    # inset at 30 m
    ins = os.path.join(indir, f"fig2_inset_{drv}_2024.tif")
    iax = fig.add_axes([*inset_pos[drv], IW, IH])
    iax.set_xticks([]); iax.set_yticks([])
    for s in iax.spines.values(): s.set_color("#777777")
    if os.path.exists(ins):
        ia, ib = read(ins); c = ia[0].astype(float)
        nonforest = c == 255; c[nonforest] = 0
        cmap = ListedColormap(["#eeeeee"] + cols); norm = BoundaryNorm(np.arange(-0.5, len(cols) + 1.5), cmap.N)
        rgba = cmap(norm(c)); rgba[nonforest] = (1, 1, 1, 1)
        iext = [ib.left, ib.right, ib.bottom, ib.top]
        iax.imshow(rgba, extent=iext, interpolation="nearest")
        cx, cy = (ib.left + ib.right) / 2, (ib.bottom + ib.top) / 2
        ax.add_patch(Rectangle((ib.left - 0.4, ib.bottom - 0.4), 0.8 + ib.right - ib.left,
                               0.8 + ib.top - ib.bottom, fill=False, ec="#333333", lw=1))
        for (xa, ya), (xb, yb) in ((((0, 1) if drv in ("edge", "isolation") else (1, 1)), (ib.left, ib.top)),
                                   (((0, 0) if drv in ("edge", "isolation") else (1, 0)), (ib.left, ib.bottom))):
            pass
        corner = 1 if drv in ("edge", "isolation") else 0
        for yy in (0, 1):
            fig.add_artist(ConnectionPatch(xyA=(corner, yy), coordsA=iax.transAxes,
                                           xyB=(cx, cy), coordsB=ax.transData, color="#555555", lw=0.8))

# biome key map (top right), numbers as in the submitted figure
kax = fig.add_axes([0.80, 0.84, 0.15, 0.14]); kax.axis("off")
if biome_edges is not None:
    bio, ext = biome_edges
    kax.contour(bio.astype(float), levels=np.arange(0.5, 7), colors="#444444", linewidths=0.6,
                extent=ext, origin="upper")
    kax.set_xlim(-74.1, -34.6); kax.set_ylim(-34.0, 5.4); kax.set_aspect("equal")
    names = {1: "Amazon", 4: "Cerrado", 5: "Caatinga", 3: "Pantanal", 2: "Atlantic Forest", 6: "Pampa"}
    num = {1: 1, 4: 2, 5: 3, 3: 4, 2: 5, 6: 6}
    rows, cols_ = np.indices(bio.shape)
    for code, n in num.items():
        m = bio == code
        if m.any():
            x = ext[0] + (cols_[m].mean() + .5) * (ext[1] - ext[0]) / bio.shape[1]
            y = ext[3] - (rows[m].mean() + .5) * (ext[3] - ext[2]) / bio.shape[0]
            kax.text(x, y, str(n), ha="center", va="center", fontsize=13)
    fig.text(0.80, 0.83, "1 Amazon  2 Cerrado  3 Caatinga\n4 Pantanal  5 Atlantic Forest  6 Pampa",
             fontsize=10, va="top")
fig.savefig(f"{out}/fig2_maps.png", dpi=100)
fig.savefig(f"{out}/fig2_maps_300dpi.png", dpi=300)
print("ok")
