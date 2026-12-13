"""Fig. 3, editorial proposal v3 (didactic): standardized PCA of the literature-based scenario
(edge <=150 m, patches <=50 ha, isolation >=5 km, >=1 fire), biomes only, 1986-2024.
a) Biplot: right = more fragmentation (PC1), up = more fire (PC2 sign flipped so fire loads +0.98;
   PCA signs are arbitrary), biome trajectories 1986 -> 2024 and labelled corners.
b) Change in fragmentation since 1986: mean of the standardized edge, small-patch and isolation
   values (the variables that load equally on PC1), minus its 1986 value; c) the same for fire.
   Both start at 0, so an increase in exposure always plots upward (no negative scores to decode).
Partial-page layout for PECON: 178 x 108 mm (v7) (double column), 7-9 pt Arial-metric font, 300 dpi.
Usage: python3 scripts/py/fig3_pca_v5.py <repo_root> [outdir]"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette, BIOME_COLORS, MM
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "axes.linewidth": 0.5, "font.size": 7.5})
d = pd.read_csv(f"{root}/data/derived/col11/exposure_biome.csv")
sc = {"Edge area": 150, "Small-sized patches": 50, "Habitat isolation": 5, "Fire frequency": 1}
w = (d[d.biome != "Brazil"].assign(keep=lambda x: x.apply(lambda r: sc[r.driver] == r.threshold, axis=1))
       .query("keep").pivot_table(index=["biome", "year"], columns="driver", values="pct_exposed"))
vars_ = ["Edge area", "Small-sized patches", "Habitat isolation", "Fire frequency"]
key = {"Edge area": "edge", "Small-sized patches": "patch", "Habitat isolation": "isolation", "Fire frequency": "fire"}
X = w[vars_].values; Z = (X - X.mean(0)) / X.std(0, ddof=1)
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
scores = U * S; load = Vt.T; ve = S**2 / (S**2).sum()
if load[0, 0] < 0: scores[:, 0] *= -1; load[:, 0] *= -1        # fragmentation to the right
if load[3, 1] < 0: scores[:, 1] *= -1; load[:, 1] *= -1        # fire up
sdf = pd.DataFrame(scores[:, :2], columns=["PC1", "PC2"], index=w.index).reset_index()
bcol = {k: v for k, v in BIOME_COLORS.items() if k != "Brazil"}

W, H = 178, 108                                   # mm; b, c keep their v6 size (39 x 42.5 mm)
fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
def mm_axes(x, y, w, h, **kw): return fig.add_axes([x / W, y / H, w / W, h / H], **kw)
ax = mm_axes(13, 11, 88, 89)
bx = mm_axes(118, 59.5, 39, 42.5); cx = mm_axes(118, 11, 39, 42.5, sharey=bx)
# corner shading/labels to make the two axes explicit
xl, yl = (-2.7, 4.3), (-1.3, 3.25)
ax.set_xlim(*xl); ax.set_ylim(*yl)
ax.text(xl[1] - 0.05, yl[0] + 0.07, "more fragmented →", ha="right", va="bottom", fontsize=7, color="#666666")
ax.text(xl[0] + 0.05, yl[1] - 0.07, "↑ more fire", ha="left", va="top", fontsize=7, color="#666666")
for bm, g in sdf.groupby("biome"):
    g = g.sort_values("year"); col = bcol[bm]
    ax.plot(g.PC1, g.PC2, color=col, lw=1.0, alpha=0.85, zorder=2)
    a = 0.2 + 0.8 * (g.year - 1986) / (2024 - 1986)
    ax.scatter(g.PC1, g.PC2, s=6, c=[(*matplotlib.colors.to_rgb(col), al) for al in a], edgecolor="none", zorder=3)
    s0, end = g.iloc[0], g.iloc[-1]
    ax.scatter(s0.PC1, s0.PC2, s=16, facecolor="white", edgecolor=col, lw=1.0, zorder=4)
    ax.annotate("", xy=(end.PC1, end.PC2), xytext=(g.iloc[-3].PC1, g.iloc[-3].PC2),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.0, mutation_scale=8), zorder=4)
    off = {"Amazon": (-6, -6), "Caatinga": (5, -6), "Cerrado": (6, 2), "Atlantic Forest": (2, -11),
           "Pampa": (5, -6), "Pantanal": (6, 0)}[bm]
    anchor = (s0.PC1, s0.PC2) if bm == "Atlantic Forest" else (end.PC1, end.PC2)
    ax.annotate(bm, anchor, xytext=off, textcoords="offset points", fontsize=8.5, color=col,
                fontweight="bold", ha="right" if off[0] < 0 else "left", va="center", zorder=5)
k = 0.75 * min(np.abs(scores[:, 0]).max() / np.abs(load[:, 0]).max(), np.abs(scores[:, 1]).max() / np.abs(load[:, 1]).max())
lab_off = {"Edge area": (4, 0), "Small-sized patches": (4, 7), "Habitat isolation": (4, -7), "Fire frequency": (4, 4)}
for i, v in enumerate(vars_):
    x, y = load[i, 0] * k, load[i, 1] * k
    ax.annotate("", xy=(x, y), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#444444", lw=0.9,
                                                             mutation_scale=7), zorder=1)
    pal = palette(key[v], 5 if key[v] != "fire" else 4)
    c = pal[-2] if key[v] != "patch" else "#555555"
    ax.annotate(v, (x, y), xytext=lab_off[v], textcoords="offset points", fontsize=7.5, color="#333333",
                fontweight="bold", ha="left", va="center", zorder=6,
                path_effects=[pe.withStroke(linewidth=2.2, foreground="white")])
ax.axhline(0, color="#bbbbbb", lw=0.5, ls="--", zorder=0); ax.axvline(0, color="#bbbbbb", lw=0.5, ls="--", zorder=0)
ax.set_xlabel(f"PC1 ({ve[0]*100:.1f}%): fragmentation (edge area, small patches, isolation)", fontsize=8)
ax.set_ylabel(f"PC2 ({ve[1]*100:.1f}%): fire exposure", fontsize=8)
ax.set_title("a) Biomes in the PCA space, 1986 → 2024", loc="left", fontsize=8.5, fontweight="bold")
ax.text(0.99, 0.985, "○ 1986   arrowhead 2024\nopacity increases with year", transform=ax.transAxes, ha="right", va="top",
        fontsize=6.5, color="#555555")
# b, c: change since 1986 in standardized units (same standardization as the PCA)
zdf = pd.DataFrame(Z, columns=vars_, index=w.index).reset_index()
zdf["frag"] = zdf[["Edge area", "Small-sized patches", "Habitat isolation"]].mean(axis=1)
zdf["fire"] = zdf["Fire frequency"]
for axx, col_, ttl in ((bx, "frag", "b) Fragmentation"), (cx, "fire", "c) Fire")):
    ends = []
    for bm, g in zdf.groupby("biome"):
        g = g.sort_values("year"); v = g[col_] - g[col_].iloc[0]
        axx.plot(g.year, v, color=bcol[bm], lw=1.2)
        ends.append([bm, v.iloc[-1]])
    ends.sort(key=lambda e: e[1]); ly = []
    rng = max(e[1] for e in ends) - min(e[1] for e in ends) + 1e-9
    for e in ends:
        y = e[1]
        if ly and y - ly[-1] < 0.32: y = ly[-1] + 0.32   # shared y-scale (b, c): min label gap in SD
        ly.append(y)
        axx.plot([2024, 2025.5, 2027], [e[1], y, y], color=bcol[e[0]], lw=0.5, clip_on=False)
        axx.text(2027.5, y, e[0], fontsize=6.5, color=bcol[e[0]], va="center", clip_on=False)
    axx.set_ylim(-0.15, 4.1); axx.set_xlim(1986, 2024); axx.set_xticks([1986, 2005, 2024])
    axx.axhline(0, color="#999999", lw=0.6, zorder=0)
    axx.set_title(ttl, loc="left", fontsize=8.5, fontweight="bold")
    axx.set_ylabel("Change since 1986 (SD)", fontsize=7.5)
bx.tick_params(labelbottom=False)
for a_ in (ax, bx, cx):
    a_.grid(color="#ececec", lw=0.5); a_.set_axisbelow(True)
    for sp in ["top", "right"]: a_.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: a_.spines[sp].set_color("#888888")
    a_.tick_params(length=2, labelsize=7, color="#888888")
bx.tick_params(labelbottom=False)
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/fig3_pca_v7.png", dpi=300); fig.savefig(f"{out}/fig3_pca_v7.pdf")
print("ok", np.round(ve[:2], 4), np.round(load[:, :2], 2).tolist(), sdf.PC2.min(), sdf.PC2.max(), sdf.PC1.min(), sdf.PC1.max())
