"""Revised Figs. 3 and 4 redrawn in the art and pixel size of the submitted figures,
applying the reviewers' requests (R1-26/R1-33 one sequential palette per driver, see palettes.py; R2-8.9 non-overlapping
class intervals, Brazil removed from the PCA, legible years; years 1986-2024, Col. 11).
Usage: python3 scripts/py/figs_original_style.py <repo_root>"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette, cmap as dcmap
root = sys.argv[1]; out = f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "axes.edgecolor": "#cccccc"})
RdPu = ["#fff7f3","#fde0dd","#fcc5c0","#fa9fb5","#f768a1","#dd3497","#ae017e","#7a0177","#49006a"]
d = pd.read_csv(f"{root}/data/derived/col11/exposure_biome.csv")
BIOMES = ["Brazil","Amazon","Caatinga","Cerrado","Atlantic Forest","Pampa","Pantanal"]

# Fig. 1 is drawn by fig1_exposure_stacked.py

# ---------------- Fig. 3: single-panel standardized PCA, biomes only ----------------
sc = {"Edge area": 150, "Small-sized patches": 50, "Habitat isolation": 5, "Fire frequency": 1}
w = (d[d.biome != "Brazil"].assign(keep=lambda x: x.apply(lambda r: sc[r.driver] == r.threshold, axis=1))
       .query("keep").pivot_table(index=["biome","year"], columns="driver", values="pct_exposed"))
vars_ = ["Edge area","Small-sized patches","Habitat isolation","Fire frequency"]
X = w[vars_].values; Z = (X - X.mean(0)) / X.std(0, ddof=1)
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
scores = U * S; load = Vt.T; ve = S**2 / (S**2).sum()
if load[0, 0] < 0: scores[:, 0] *= -1; load[:, 0] *= -1   # edge loads positive on PC1
sdf = pd.DataFrame(scores[:, :2], columns=["PC1","PC2"], index=w.index).reset_index()
bcol = {"Amazon":"#F8766D","Caatinga":"#B79F00","Cerrado":"#00BA38",
        "Atlantic Forest":"#00BFC4","Pampa":"#619CFF","Pantanal":"#F564E3"}
fig, ax = plt.subplots(figsize=(18, 12), dpi=100)
for bm, g in sdf.groupby("biome"):
    g = g.sort_values("year"); col = bcol[bm]
    ax.plot(g.PC1, g.PC2, color=col, lw=1.6, alpha=0.7, zorder=2)
    a = 0.25 + 0.75 * (g.year - 1986) / (2024 - 1986)
    for (_, rr), al in zip(g.iterrows(), a):
        ax.scatter(rr.PC1, rr.PC2, s=90, color=col, alpha=al, edgecolor="none", zorder=3)
    for yr in (1986, 2024):
        rr = g[g.year == yr].iloc[0]
        ax.annotate(str(yr), (rr.PC1, rr.PC2), xytext=((8, 8 if yr == 2024 else -16) if bm != "Pantanal" else (-52, 0)),
                    textcoords="offset points", fontsize=17, color="#333333", zorder=4)
    end = g.iloc[-1]
    ax.annotate("", xy=(end.PC1, end.PC2), xytext=(g.iloc[-3].PC1, g.iloc[-3].PC2),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.6, mutation_scale=22), zorder=3)
k = 0.8 * min(np.abs(scores[:, 0]).max() / np.abs(load[:, 0]).max(),
              np.abs(scores[:, 1]).max() / np.abs(load[:, 1]).max())
lab_off = {"Edge area": (10, 14), "Small-sized patches": (10, -22),
           "Habitat isolation": (10, 18), "Fire frequency": (-12, 0)}
for i, v in enumerate(vars_):
    ax.annotate("", xy=(load[i,0]*k, load[i,1]*k), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color="#1f3fbf", lw=2.2, mutation_scale=22))
    ax.annotate(v, (load[i,0]*k, load[i,1]*k), xytext=lab_off[v], textcoords="offset points",
                color="#d01c1c", fontsize=20, ha="right" if v == "Fire frequency" else "left", va="center", fontweight="bold")
ax.axhline(0, color="#bbbbbb", lw=0.8, ls="--"); ax.axvline(0, color="#bbbbbb", lw=0.8, ls="--")
ax.set_xlabel(f"PC1 ({ve[0]*100:.1f}%)", fontsize=22); ax.set_ylabel(f"PC2 ({ve[1]*100:.1f}%)", fontsize=22)
ax.tick_params(labelsize=17); ax.grid(color="#ebebeb"); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_color("#333333")
hand = [plt.Line2D([], [], marker="o", color=c, lw=1.6, ms=11) for c in bcol.values()]
ax.legend(hand, list(bcol), title="Biome", fontsize=17, title_fontsize=19, frameon=False,
          loc="center left", bbox_to_anchor=(1.01, 0.5))
fig.text(0.99, 0.02, "Point opacity increases from 1986 (light) to 2024 (dark)", ha="right", fontsize=14, color="#555555")
fig.tight_layout(); fig.savefig(f"{out}/fig3_pca.png", dpi=100); fig.savefig(f"{out}/fig3_pca.pdf"); plt.close(fig)

# ---------------- Fig. 4: heatmap, original ggplot theme_minimal layout ----------------
from matplotlib.colors import LinearSegmentedColormap
a = pd.read_csv(f"{root}/outputs/col11/tables/tableS8a_exposure_by_ibge_vegetation_type.csv")
b = pd.read_csv(f"{root}/outputs/col11/tables/tableS8b_ranking_sensitivity.csv")
b = b[b.scenario == "2024, equal weights"].sort_values("mean_pct")   # most exposed on top
m = a[a.year == 2024].pivot(index="legenda_1", columns="driver", values="pct").loc[b.legenda_1, vars_]
keys = ["edge", "patch", "isolation", "fire"]
fig = plt.figure(figsize=(20.48, 17.92), dpi=100)
ax = fig.add_axes([0.355, 0.235, 0.45, 0.745])
ims = []
for j, k in enumerate(keys):       # each column in the palette of its driver (as in Figs. 1 and 2)
    col = np.full(m.shape, np.nan); col[:, j] = m.values[:, j]
    ims.append(ax.imshow(col, cmap=dcmap(k), vmin=0, vmax=100, aspect="auto", origin="lower",
                         extent=(-0.5, m.shape[1] - 0.5, -0.5, m.shape[0] - 0.5)))
for i in range(m.shape[0]):
    for j in range(m.shape[1]):
        v = m.values[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=27,
                color="white" if v > 45 else "black")
ax.set_xlim(-0.5, m.shape[1] - 0.5); ax.set_ylim(-0.5, m.shape[0] - 0.5)
ax.set_xticks(range(4), ["Edge Area\n(≤150 m)", "Small-Sized Patches\n(≤50 ha)",
                         "Habitat Isolation\n(≥5 km)", "Fire\n(≥1 since 1985)"],
              rotation=45, ha="right", rotation_mode="anchor", fontsize=26, color="#4d4d4d")
ax.set_yticks(range(m.shape[0]), b.type, fontsize=26, color="#4d4d4d")
ax.tick_params(length=12, color="#e5e5e5", width=2)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xlabel("Degradation Driver", fontsize=34, labelpad=14)
fig.text(0.835, 0.70, "% exposed\n(2024)", fontsize=32, va="bottom")
for j, (k, im) in enumerate(zip(keys, ims)):
    cax = fig.add_axes([0.84 + j * 0.035, 0.42, 0.018, 0.26])
    cb = fig.colorbar(im, cax=cax); cb.outline.set_visible(False)
    cb.set_ticks([0, 25, 50, 75, 100]); cb.ax.tick_params(labelsize=20, length=0)
    if j < 3: cb.ax.set_yticklabels([])
fig.savefig(f"{out}/fig4_forest_type_exposure.png", dpi=100); fig.savefig(f"{out}/fig4_forest_type_exposure.pdf"); plt.close(fig)
print("ok", ve[:2])
