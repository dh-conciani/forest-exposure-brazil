"""Supplementary figure: PCA robustness by biome (companion to Fig. 3).
a) Pooled PCA with variables centered and scaled WITHIN each biome (temporal covariation only;
   same as analysis B in scripts/04_pca_correlations.R / Table S5).
b) Loadings of (a) and of a separate standardized PCA for each biome (1986-2024, 39 years each).
Same literature-based scenario as Fig. 3 (edge <=150 m, patches <=50 ha, isolation >=5 km, >=1 fire).
Signs: PC1 oriented so edge area loads positively; PC2 so fire loads positively (signs are arbitrary).
Usage: python3 scripts/py/figS_pca_biomes.py <repo_root> [outdir]   -> figS_pca_biomes.png/.pdf + table csv"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette, BIOME_COLORS, MM
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else f"{root}/outputs/col11/figures"
tabout = f"{root}/outputs/col11/tables" if len(sys.argv) <= 2 else out
plt.rcParams.update({"font.family": "Liberation Sans", "axes.linewidth": 0.5, "font.size": 7})
d = pd.read_csv(f"{root}/data/derived/col11/exposure_biome.csv")
sc = {"Edge area": 150, "Small-sized patches": 50, "Habitat isolation": 5, "Fire frequency": 1}
w = (d[d.biome != "Brazil"].assign(keep=lambda x: x.apply(lambda r: sc[r.driver] == r.threshold, axis=1))
       .query("keep").pivot_table(index=["biome", "year"], columns="driver", values="pct_exposed"))
vars_ = ["Edge area", "Small-sized patches", "Habitat isolation", "Fire frequency"]
short = {"Edge area": "Edge", "Small-sized patches": "Small patches", "Habitat isolation": "Isolation", "Fire frequency": "Fire"}
vcol = {"Edge area": palette("edge", 5)[-2], "Small-sized patches": "#555555",
        "Habitat isolation": palette("isolation", 5)[-2], "Fire frequency": palette("fire", 4)[-2]}
bcol = {k: v for k, v in BIOME_COLORS.items() if k != "Brazil"}

def pca(X):
    sd = X.std(0, ddof=1); sd[sd == 0] = 1
    Z = (X - X.mean(0)) / sd
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    sc_, ld = U * S, Vt.T
    if ld[0, 0] < 0: sc_[:, 0] *= -1; ld[:, 0] *= -1
    if ld[3, 1] < 0: sc_[:, 1] *= -1; ld[:, 1] *= -1
    return sc_, ld, S**2 / (S**2).sum()

rows = []
# a) within-biome centered and scaled, pooled (analysis B)
Xw = w[vars_].groupby(level="biome").transform(lambda s: (s - s.mean()) / s.std(ddof=1)).values
sA, lA, vA = pca(Xw)
res = [("All biomes, within-biome\ncentred (pooled)", lA, vA)]
for b in bcol:
    _, lB, vB = pca(w.loc[b][vars_].values); res.append((b, lB, vB))
for name, L_, V_ in res:
    for j, v in enumerate(vars_):
        rows.append(dict(analysis=name.replace("\n", " "), driver=v, PC1=L_[j, 0], PC2=L_[j, 1], var_PC1=V_[0], var_PC2=V_[1]))
W, H = 190, 100
fig = plt.figure(figsize=(W * MM, H * MM), dpi=300)
ax = fig.add_axes([12 / W, 11 / H, 70 / W, 78 / H])
bio = np.asarray(w.index.get_level_values("biome"))
for b in bcol:
    m = bio == b; ax.scatter(sA[m, 0], sA[m, 1], s=4, color=bcol[b], alpha=0.75, lw=0, label=b)
k = 3.0
off = {"Edge area": (-30, 5), "Small-sized patches": (4, -1), "Habitat isolation": (4, -2), "Fire frequency": (4, -2)}
for j, v in enumerate(vars_):
    x, y = lA[j, 0] * k, lA[j, 1] * k
    ax.annotate("", xy=(x, y), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.0, mutation_scale=7), zorder=5)
    ax.annotate(short[v], (x, y), xytext=off[v], textcoords="offset points", color="#333333", fontsize=7, fontweight="bold",
                va="center", path_effects=[pe.withStroke(linewidth=2, foreground="white")], zorder=6)
ax.axhline(0, color="#bbbbbb", lw=0.4, ls="--", zorder=0); ax.axvline(0, color="#bbbbbb", lw=0.4, ls="--", zorder=0)
ax.set_ylim(-3.2, 1.8)
ax.set_xlabel(f"PC1 ({vA[0]*100:.1f}%)", fontsize=7.5); ax.set_ylabel(f"PC2 ({vA[1]*100:.1f}%)", fontsize=7.5)
ax.set_title("a) PCA with each biome centred and scaled", loc="left", fontsize=8, fontweight="bold")
ax.legend(fontsize=6, frameon=False, loc="lower left", handletextpad=0.2, markerscale=2, borderaxespad=0.2)
ax.tick_params(length=2, labelsize=6.5, color="#888888")
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#888888")
# b) loadings heatmap: pooled within-biome + one PCA per biome
hx = fig.add_axes([120 / W, 11 / H, 66 / W, 72 / H])
M = np.array([[r[1][j, pc] for pc in (0, 1) for j in range(4)] for r in res])
hx.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        hx.text(j, i, f"{M[i, j]:.2f}".replace("-", "−"), ha="center", va="center", fontsize=6,
                color="white" if abs(M[i, j]) > 0.6 else "#222222")
hx.set_xticks(range(8)); hx.set_xticklabels(["Edge", "Patch", "Isol.", "Fire"] * 2, fontsize=6.5)
hx.set_yticks(range(len(res)))
hx.set_yticklabels([f"{n}  ({V[0]*100:.0f}% | {V[1]*100:.0f}%)" for n, _, V in res], fontsize=6.5)
for t, (n, _, _) in zip(hx.get_yticklabels(), res): t.set_color(bcol.get(n, "#222222"))
hx.axvline(3.5, color="white", lw=2.5)
hx.text(1.5, -0.65, "PC1", ha="center", fontsize=7.5, fontweight="bold"); hx.text(5.5, -0.65, "PC2", ha="center", fontsize=7.5, fontweight="bold")
fig.text(140 / W, 96 / H, "b) Loadings (% variance PC1 | PC2)", ha="center", va="top", fontsize=8, fontweight="bold")
hx.tick_params(length=0)
for sp in hx.spines.values(): sp.set_visible(False)
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/figS_pca_biomes.png", dpi=300); fig.savefig(f"{out}/figS_pca_biomes.pdf")
t = pd.DataFrame(rows); os.makedirs(tabout, exist_ok=True); t.to_csv(f"{tabout}/tableS_pca_biomes_loadings.csv", index=False)
print(t.round(2).to_string())
