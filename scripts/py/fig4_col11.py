"""Fig. 4 (Col. 11, IBGE 2026): same layout as scripts/07 (ggplot), drawn with matplotlib
because R is not available in the build environment. Reads outputs/col11/tables/tableS8a/S8b."""
import sys, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
root = sys.argv[1]
a = pd.read_csv(f"{root}/outputs/col11/tables/tableS8a_exposure_by_ibge_vegetation_type.csv")
b = pd.read_csv(f"{root}/outputs/col11/tables/tableS8b_ranking_sensitivity.csv")
b = b[b.scenario == "2024, equal weights"].sort_values("mean_pct")
order = ["Edge area", "Small-sized patches", "Habitat isolation", "Fire frequency"]
labs = ["Edge area\n(≤ 150 m)", "Small-sized patches\n(≤ 50 ha)", "Habitat isolation\n(≥ 5 km)", "Fire\n(≥ 1 since 1985)"]
m = a[a.year == 2024].pivot(index="legenda_1", columns="driver", values="pct").loc[b.legenda_1, order]
rdpu = LinearSegmentedColormap.from_list("RdPu", ["#fff7f3","#fde0dd","#fcc5c0","#fa9fb5","#f768a1","#dd3497","#ae017e","#7a0177","#49006a"])
fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
im = ax.imshow(m.values, cmap=rdpu, vmin=0, vmax=100, aspect="auto", origin="lower")
for i in range(m.shape[0]):
    for j in range(m.shape[1]):
        v = m.values[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=11, color="white" if v > 40 else "#262626")
ax.set_xticks(range(4), labs, fontsize=10); ax.set_yticks(range(m.shape[0]), b.type, fontsize=10)
ax.set_xticks(np.arange(-.5, 4), minor=True); ax.set_yticks(np.arange(-.5, m.shape[0]), minor=True)
ax.grid(which="minor", color="white", linewidth=1); ax.tick_params(which="minor", length=0)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03); cb.set_label("% of forest\nexposed (2024)", fontsize=11)
fig.tight_layout(); fig.savefig(f"{root}/outputs/col11/figures/fig4_forest_type_exposure_ranking.png")
fig.savefig(f"{root}/outputs/col11/figures/fig4_forest_type_exposure_ranking.pdf")
