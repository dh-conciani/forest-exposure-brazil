"""Fig. 1 (revised): % of forest exposed to each driver, 1986-2024, by biome (MapBiomas Col. 11).
Stacked, mutually exclusive classes; one sequential palette per driver (palettes.py), darker = more severe.
Layout: driver titles above each row, Brazil first (grey), continuous biome columns, y scale 0-100% for
edge area and 0-40% for the other drivers, print-size fonts (>= ~8 pt at 180 mm width).
Dashed line: literature-based reference threshold (edge <=150 m, patches <=50 ha, isolation >=5 km, >=1 fire),
the scenario used in the Abstract, Highlights and Fig. 4. Bottom strip: % of forest burned each year
(Table S19), showing that cumulative fire exposure grows through extreme years, not a steady rise.
Usage: python3 scripts/py/fig1_exposure_stacked.py <repo_root> [outdir]"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "axes.edgecolor": "#cccccc"})
d = pd.read_csv(f"{root}/data/derived/col11/exposure_biome.csv")
BIOMES = ["Brazil", "Amazon", "Caatinga", "Cerrado", "Atlantic Forest", "Pampa", "Pantanal"]

def excl(sub, thr, increasing):
    w = sub.pivot(index="year", columns="threshold", values="pct_exposed")[thr]
    if increasing:
        e = w.diff(axis=1); e[thr[0]] = w[thr[0]]
    else:
        e = w - w.shift(-1, axis=1); e[thr[-1]] = w[thr[-1]]
    return e.clip(lower=0)

# driver, key, tag, legend title, thresholds, increasing, labels (same wording as Fig. 2), y max
REF = {"Edge area": 150, "Small-sized patches": 50, "Habitat isolation": 5, "Fire frequency": 1}
REFLAB = {"Edge area": "≤150 m", "Small-sized patches": "≤50 ha", "Habitat isolation": "≥5 km", "Fire frequency": "≥1 fire"}
specs = [
 ("Edge area", "edge", "a)", "Distance to\nedge (m)", [30, 60, 90, 120, 150, 300, 600, 1000], True,
  ["≤30", "31–60", "61–90", "91–120", "121–150", "151–300", "301–600", "601–1,000"], 100),
 ("Small-sized patches", "patch", "b)", "Patch size\n(ha)", [5, 10, 25, 50, 100], True,
  ["≤5", "6–10", "11–25", "26–50", "51–100"], 40),
 ("Habitat isolation", "isolation", "c)", "Isolation\ndistance (km)", [0.5, 1, 2, 5, 10], False,
  ["0.5–<1", "1–<2", "2–<5", "5–<10", "≥10"], 40),
 ("Fire frequency", "fire", "d)", "Number of fires\n(1985–2024)", [1, 2, 3, 4], False,
  ["1", "2", "3", "4+"], 40),
]
fig = plt.figure(figsize=(18, 19.42), dpi=100)   # 190 x 205 mm (PECON double column)
L, R, T, B = 0.065, 0.81, 0.93, 0.008
B2 = B + 0.100                                # top of the annual-burned strip
STRIP = 0.035                                # space for the driver title above each row
GAP = 0.012                                   # extra space after the Brazil column
ncol, nrow = 7, 4; cw = (R - L - GAP) / ncol; rh = (T - B2) / nrow
YB, YT = B + 0.012, T + 0.055
fig.add_artist(Rectangle((L + 0.001, T + 0.005), cw - 0.002, YT - T - 0.005, facecolor="#f2f2f2",
                         edgecolor="none", zorder=-10, transform=fig.transFigure))   # Brazil title cell
for c in range(1, len(BIOMES)):
    xd = L + c * cw + GAP - 0.0005 if c > 1 else L + cw + GAP / 2
    fig.add_artist(plt.Line2D([xd, xd], [YB, YT], color="#d9d9d9", linewidth=1.2, zorder=-9))
for r, (drv, key, tag, ltitle, thr, inc, labs, ymax) in enumerate(specs):
    sev = list(range(len(thr)))
    if inc: sev = sev[::-1]
    pal = palette(key, len(thr)); colors = [pal[s] for s in sev]
    for c, bm in enumerate(BIOMES):
        x0 = L + c * cw + (GAP if c > 0 else 0)
        ax = fig.add_axes([x0 + 0.004, T - (r + 1) * rh + 0.012, cw - 0.008, rh - STRIP - 0.012])
        if c == 0: ax.set_facecolor("#f2f2f2")   # Brazil: grey only inside the panels
        else: ax.patch.set_alpha(0)
        sub = d[(d.driver == drv) & (d.biome == bm)]
        if drv == "Fire frequency":
            w = sub.pivot(index="year", columns="threshold", values="pct_exposed")
            e = pd.DataFrame({1: w[1] - w[2], 2: w[2] - w[3], 3: w[3] - w[4], 4: w[4]})
        else:
            e = excl(sub, thr, inc)
        order = np.argsort(sev)[::-1]
        ax.stackplot(e.index, *[e.iloc[:, i].values for i in order],
                     colors=[colors[i] for i in order], linewidth=0)
        ref = sub[sub.threshold == REF[drv]].sort_values("year")
        ax.plot(ref.year, ref.pct_exposed, color="#111111", lw=1.8, ls=(0, (4, 2.5)), zorder=5)
        top = e.sum(axis=1).max()
        assert top <= ymax + 0.5, (drv, bm, top)
        ax.set_ylim(0, ymax); ax.set_xlim(1986, 2024)
        ax.set_xticks([1986, 2005, 2024]); ax.set_xticks([1986, 2024]); ax.set_xticks([2005], minor=True)
        ax.tick_params(axis="x", which="both", labelsize=20, length=0, pad=6, labelbottom=False)
        for lab, ha in zip(ax.get_xticklabels(), ["left", "right"]): lab.set_ha(ha)
        step = 25 if ymax == 100 else 10
        ax.set_yticks(np.arange(0, ymax + 1, step))
        ax.set_yticks(np.arange(step / 2, ymax, step), minor=True)
        ax.grid(axis="y", which="both", color="#e6e6e6", linewidth=1)
        ax.grid(axis="x", which="both", color="#eeeeee", linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ["top", "right", "bottom"]: ax.spines[s].set_visible(False)
        ax.spines["left"].set_visible(c > 0); ax.spines["left"].set_color("#dddddd")
        ax.tick_params(axis="y", length=0, labelsize=20, labelcolor="#4d4d4d", labelleft=(c == 0))
        if r == 0:
            fig.text(x0 + cw / 2, T + 0.03, bm.replace("Atlantic Forest", "Atlantic\nForest"),
                     fontsize=30, ha="center", va="center", linespacing=0.95,
                     fontweight="bold" if c == 0 else "normal")
    # driver strip title above the row, with a rule in the driver's colour
    ytop = T - r * rh
    fig.add_artist(Rectangle((L + 0.006, ytop - 0.026), 0.006, 0.022, facecolor=pal[-2] if key != "patch" else "#555555",
                             edgecolor="none", transform=fig.transFigure))
    fig.text(L + 0.017, ytop - 0.004, f"{tag} {drv}", fontsize=30, fontweight="bold", va="top",
             color="#222222", zorder=5,
             bbox=dict(facecolor="white", edgecolor="none", pad=4))
    hand = [Patch(facecolor=colors[i], edgecolor="none") for i in range(len(thr))]
    if not inc: hand, hl = hand[::-1], labs[::-1]
    else: hl = list(labs)
    hand = hand + [plt.Line2D([], [], color="#111111", lw=1.8, ls=(0, (4, 2.5)))]
    hl = hl + [f"literature-based\nthreshold ({REFLAB[drv]})"]
    lg = fig.legend(hand, hl, title=ltitle, loc="upper left", bbox_to_anchor=(0.822, ytop - STRIP + 0.006),
                    frameon=False, fontsize=17, title_fontsize=20, handlelength=1.6,
                    handleheight=1.15, labelspacing=0.3)
    lg._legend_box.align = "left"
fb = pd.read_csv(f"{root}/outputs/col11/tables/tableS19_fire_annual.csv")
fire_pal = palette("fire", 4)
for c, bm in enumerate(BIOMES):
    x0 = L + c * cw + (GAP if c > 0 else 0)
    sax = fig.add_axes([x0 + 0.004, B + 0.03, cw - 0.008, B2 - B - 0.03 - 0.022])
    if c == 0: sax.set_facecolor("#f2f2f2")
    else: sax.patch.set_alpha(0)
    g = fb[fb.biome == bm].sort_values("year")
    sax.bar(g.year, g.pct_forest_burned, width=0.8, color=fire_pal[2], linewidth=0)
    sax.set_xlim(1985.5, 2024.5); sax.set_ylim(0, 12)
    sax.set_xticks([1986, 2024]); sax.set_xticks([2005], minor=True)
    sax.tick_params(axis="x", which="both", labelsize=20, length=0, pad=6)
    for lab, ha in zip(sax.get_xticklabels(), ["left", "right"]): lab.set_ha(ha)
    sax.set_yticks([0, 5, 10]); sax.tick_params(axis="y", length=0, labelsize=16, labelcolor="#4d4d4d", labelleft=(c == 0))
    sax.grid(axis="y", color="#e6e6e6", linewidth=1); sax.grid(axis="x", which="both", color="#eeeeee", linewidth=0.8)
    sax.set_axisbelow(True)
    for sp in ["top", "right", "bottom"]: sax.spines[sp].set_visible(False)
    sax.spines["left"].set_visible(c > 0); sax.spines["left"].set_color("#dddddd")
fig.text(L + 0.017, B2 - 0.004, "Forest burned each year (%)", fontsize=22, fontstyle="italic", va="top",
         color="#222222", zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=3))
fig.text(0.008, (T + B2) / 2, "% of forests exposed to degradation driver", rotation=90,
         fontsize=30, va="center")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/fig1_exposure_stacked.png", dpi=100)
fig.savefig(f"{out}/fig1_exposure_stacked_300dpi.png", dpi=300)
fig.savefig(f"{out}/fig1_exposure_stacked.pdf"); plt.close(fig)
print("ok")
