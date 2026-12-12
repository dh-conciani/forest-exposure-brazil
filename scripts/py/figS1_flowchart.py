"""Supplementary Fig. S1: methodological workflow (MapBiomas Collection 11, 1986-2024).
Same typography as Figs. 1, 3 and 4 (Liberation Sans); drivers use the RdPu accent of the maps.
Usage: python3 scripts/py/figS1_flowchart.py <repo_root>"""
import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
root = sys.argv[1]; out = f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans"})

cols = [
 ("1  Inputs", "#f0f0f0", "#636363", [
   ("MapBiomas land use\nand land cover", "Collection 11, annual,\n1985–2024, 30 m"),
   ("MapBiomas Degradation\nModule", "Collection 11: edge area,\npatch size, fire frequency"),
   ("IBGE maps", "biomes (2019) and Regiões\nFitoecológicas (2026)"),
   ("Protected areas", "CNUC/MMA and FUNAI (2026)"),
   ("Accuracy statistics", "MapBiomas Collection 11")]),
 ("2  Masks\n(GEE, per year)", "#e8f1e4", "#4d7c3f", [
   ("Forest", "classes 3, 5, 6, 49"),
   ("Native vegetation", "all native classes; Pantanal:\nwater and wetlands\nin the matrix"),
   ("Anthropogenic", "all other uses\n(create edges)"),
   ("Stable forest", "forest in every year\n1986–2024")]),
 ("3  Degradation\ndrivers (GEE, 30 m)", "#fde0dd", "#ae017e", [
   ("Edge area", "distance to anthropogenic\nuse, ≤30 … ≤1,000 m"),
   ("Small-sized patches", "8-neighbour native patches\n(LSMetrics-based)\n≤5 … ≤100 ha"),
   ("Habitat isolation", "100 m, EPSG:5880; sources\n≥100–1,000 ha, targets\n≤25–100 ha; ≥0.5 … ≥10 km"),
   ("Fire frequency", "fires since 1985 in forest\nof year t; ≥1 … ≥10 fires")]),
 ("4  Area tabulation\n(GEE)", "#ede7f3", "#6a51a3", [
   ("Area (ha), 30 m", "by class × biome × year"),
   ("IBGE forest types", "exposure by vegetation type"),
   ("Fragment counts", "LSMetrics, size classes\n<0.5 to ≥10,000 ha"),
   ("Annual burned forest", "and stable-forest\nexposure"),
   ("Protected forest,\nedge age", "2024; 1986–2024")]),
 ("5  Analysis\n(R / Python)", "#e6eef7", "#2b6aa6", [
   ("% of forest exposed", "driver × threshold ×\nbiome × year (Figs. 1, 2)"),
   ("Trends and rates", "Mann–Kendall, Sen's slope,\nBH (Tables S6, S10)"),
   ("Covariation", "standardized PCA,\ncorrelations (Fig. 3, S5;\nTables S8, S9)"),
   ("Sensitivity", "thresholds (Fig. S4, S7),\ndenominator (S11, S14),\nMMU (S15), Col. 9 × 11 (S1)"),
   ("Context", "forest types (Box 1, Fig. 4,\nS12), fragments (S13, Fig. S6),\nS3, S16–S19")]),
]

W, H = 7.48, 3.9                              # 190 mm wide, as a full-width figure
fig = plt.figure(figsize=(W, H), dpi=300)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
n = len(cols); mx, gap = 0.08, 0.17
cw = (W - 2 * mx - gap * (n - 1)) / n
top, bottom = H - 0.48, 0.10
for i, (title, fc, ec, boxes) in enumerate(cols):
    x0 = mx + i * (cw + gap)
    ax.text(x0 + cw / 2, H - 0.22, title, ha="center", va="center", fontsize=7.0, linespacing=1.1,
            weight="bold", color=ec)
    m = len(boxes); bg = 0.07
    bh = (top - bottom - bg * (m - 1)) / m
    for j, (head, body) in enumerate(boxes):
        y0 = top - (j + 1) * bh - j * bg
        ax.add_patch(FancyBboxPatch((x0, y0), cw, bh, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc=fc, ec=ec, lw=0.8))
        ax.text(x0 + cw / 2, y0 + bh - 0.09, head, ha="center", va="top", fontsize=6.0,
                weight="bold", color="#222222", linespacing=1.1)
        nl = head.count("\n") + 1
        ax.text(x0 + cw / 2, y0 + bh - 0.09 - 0.115 * nl - 0.04, body, ha="center", va="top",
                fontsize=5.0, color="#333333", linespacing=1.2)
    if i < n - 1:
        ax.annotate("", xy=(x0 + cw + gap - 0.015, (top + bottom) / 2),
                    xytext=(x0 + cw + 0.015, (top + bottom) / 2),
                    arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#555555", mutation_scale=9))
fig.savefig(f"{out}/figS1_flowchart.png", dpi=300)
fig.savefig(f"{out}/figS1_flowchart.pdf")
print("ok")
