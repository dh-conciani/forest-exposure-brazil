"""Fig. 4 / Box 1 (revised): % of each IBGE forest type exposed to each driver in 2024
(MapBiomas Col. 11 x IBGE Regioes Fitoecologicas 2026), same style as Fig. 1 (v5):
white background, bold driver titles with a short marker in the driver colour, one sequential
palette per driver (palettes.py, 0-100 %), print-size fonts (>= 8 pt at 180 mm width).
Rows ordered by the ranking (mean % across drivers, Table S12b).
Usage: python3 scripts/py/fig4_forest_type_exposure.py <repo_root> [outdir]"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import Normalize, to_rgb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette, cmap
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans"})
a = pd.read_csv(f"{root}/outputs/col11/tables/tableS8a_exposure_by_ibge_vegetation_type.csv")
b = pd.read_csv(f"{root}/outputs/col11/tables/tableS8b_ranking_sensitivity.csv")
b = b[b.scenario == "2024, equal weights"].sort_values("rank_mean_pct")
NAMES = {"Floresta Estacional Semidecidual": ("SSF", "Semideciduous Seasonal Forest"),
         "Floresta Ombrófila Mista": ("MOF", "Mixed Ombrophilous Forest"),
         "Floresta Estacional Decidual": ("DSF", "Deciduous Seasonal Forest"),
         "Floresta Estacional Sempre-Verde": ("ESF", "Evergreen Seasonal Forest"),
         "Floresta Ombrófila Aberta": ("OOF", "Open Ombrophilous Forest"),
         "Floresta Ombrófila Densa": ("DOF", "Dense Ombrophilous Forest")}
DRV = [("Edge area", "edge", "Edge area", "≤150 m"),
       ("Small-sized patches", "patch", "Small patches", "≤50 ha"),
       ("Habitat isolation", "isolation", "Habitat isolation", "≥5 km"),
       ("Fire frequency", "fire", "Fire", "≥1 since 1985")]
m = a[a.year == 2024].pivot(index="legenda_1", columns="driver", values="pct").loc[b.legenda_1]

W, H = 7.09, 3.6                         # 180 mm wide
fig = plt.figure(figsize=(W, H), dpi=300)
L, R, T, B = 0.365, 0.985, 0.83, 0.19   # heat-map area (figure fractions)
nr, nc = len(m), len(DRV); cw, rh = (R - L) / nc, (T - B) / nr
norm = Normalize(0, 100)
for j, (drv, key, title, thr) in enumerate(DRV):
    x0 = L + j * cw
    cm = cmap(key)
    # column title: marker in the driver colour + bold name + threshold
    mk = palette(key, 5)[-2] if key != "patch" else "#555555"
    fig.add_artist(Rectangle((x0 + 0.008, T + 0.035), 0.006, 0.09, facecolor=mk, edgecolor="none",
                             transform=fig.transFigure))
    fig.text(x0 + 0.020, T + 0.125, title, fontsize=8.5, fontweight="bold", va="top", color="#222222",
             wrap=True)
    fig.text(x0 + 0.020, T + 0.035, thr, fontsize=8, va="bottom", color="#4d4d4d")
    for i, lg in enumerate(m.index):
        v = m.loc[lg, drv]; y0 = T - (i + 1) * rh
        c = cm(norm(v))
        fig.add_artist(Rectangle((x0, y0), cw, rh, facecolor=c, edgecolor="white", linewidth=1.5,
                                 transform=fig.transFigure))
        lum = np.dot(to_rgb(c), [0.299, 0.587, 0.114])
        fig.text(x0 + cw / 2, y0 + rh / 2, f"{v:.1f}", fontsize=8.5, ha="center", va="center",
                 color="white" if lum < 0.55 else "#222222")
    # one colour bar per column (0-100 %)
    cax = fig.add_axes([x0 + 0.025, 0.115, cw - 0.05, 0.026])
    cax.imshow(np.linspace(0, 100, 256)[None, :], cmap=cm, norm=norm, aspect="auto", extent=(0, 100, 0, 1))
    cax.set_yticks([]); cax.set_xticks([0, 50, 100], ["0", "50", "100%"]); cax.tick_params(labelsize=7, length=2, pad=1.5,
                                                                         colors="#4d4d4d")
    for s in cax.spines.values(): s.set_visible(False)
fig.text(L + (R - L) / 2, 0.01, "% of forest exposed in 2024", fontsize=8, ha="center", va="bottom",
         color="#4d4d4d")
# rows: rank, abbreviation (bold), full name
fig.text(0.012, T + 0.035, "Rank", fontsize=8, va="bottom", color="#4d4d4d")
for i, lg in enumerate(m.index):
    yc = T - (i + 0.5) * rh; ab, nm = NAMES[lg]
    fig.text(0.030, yc, f"{i + 1}", fontsize=8.5, ha="center", va="center", color="#4d4d4d")
    fig.text(0.060, yc, ab, fontsize=8.5, fontweight="bold", va="center", color="#222222")
    fig.text(0.115, yc, nm, fontsize=8, va="center", color="#333333")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/fig4_forest_type_exposure.png", dpi=300)
fig.savefig(f"{out}/fig4_forest_type_exposure.pdf"); plt.close(fig)
print("ok")
