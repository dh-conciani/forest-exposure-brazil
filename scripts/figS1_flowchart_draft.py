"""Draft methods flowchart (Supplementary Fig. S1). Placeholder layout, to be redrawn."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

cols = [
    ("Inputs", "#dbe9f6", [
        "MapBiomas LULC\nCollection 11\nannual, 1985–2024, 30 m",
        "MapBiomas Fire\nCollection 5\nannual burned area",
        "IBGE biomes (2019)\n1:250,000",
        "IBGE potential\nvegetation map\n1:250,000"]),
    ("Pre-processing (GEE)", "#e5f5e0", [
        "Forest mask\nclasses 3, 5, 6, 49",
        "Native vegetation mask\n3, 4, 5, 6, 11, 12, 49, 50",
        "Anthropogenic mask\nall other classes\n(except 13, 29, 32, 33)"]),
    ("Driver rasters (GEE)", "#fde0c5", [
        "Edge area\ndistance to anthropogenic\n30–1,000 m",
        "Small-sized patches\nconnected pixels\n3–75 ha",
        "Habitat isolation\n100 m grid, 0.5–10 km",
        "Fire frequency\nburned ≥1… times\n1985–t"]),
    ("Area tabulation (GEE)", "#f2e0f5", [
        "pixelArea (ha)\nreduceRegion sum\nby class × biome × year",
        "Forest-type tables\n(IBGE vegetation)"]),
    ("Analysis (R)", "#eeeeee", [
        "% forest exposed\nper driver × threshold",
        "Trends: Mann-Kendall\n+ Sen’s slope (BH)",
        "PCA and correlations\n(raw, first differences)",
        "Rank stability\n(Kendall’s W)",
        "Denominator\ndecomposition",
        "Forest-type exposure\nranking (Box 1)"]),
]

fig, ax = plt.subplots(figsize=(14, 7.5))
ax.set_xlim(0, len(cols)); ax.set_ylim(0, 1); ax.axis("off")
w, gap = 0.82, 0.018
centers = []
for i, (title, color, boxes) in enumerate(cols):
    x0 = i + (1 - w) / 2
    ax.text(i + 0.5, 0.97, title, ha="center", va="center", fontsize=12, weight="bold")
    n = len(boxes); h = (0.9 - gap * (n + 1)) / n
    cs = []
    for j, b in enumerate(boxes):
        y0 = 0.92 - gap - (j + 1) * h - j * gap
        ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.005,rounding_size=0.02",
                                    fc=color, ec="#555555", lw=1))
        ax.text(i + 0.5, y0 + h / 2, b, ha="center", va="center", fontsize=9)
        cs.append(y0 + h / 2)
    centers.append(cs)
for i in range(len(cols) - 1):
    ax.annotate("", xy=(i + 1 + (1 - w) / 2 - 0.005, 0.47), xytext=(i + (1 + w) / 2 + 0.005, 0.47),
                arrowprops=dict(arrowstyle="-|>", lw=2, color="#333333"))
ax.text(len(cols) / 2, 0.005, "DRAFT — placeholder for Supplementary Figure S1 (to be redrawn)",
        ha="center", fontsize=9, color="#aa0000", style="italic")
plt.tight_layout()
plt.savefig("outputs/col11/figures/figS1_flowchart_draft.png", dpi=150)
print("ok")
