"""Fig. 3, editorial proposal v2: standardized PCA of the literature-based scenario (edge <=150 m,
patches <=50 ha, isolation >=5 km, >=1 fire), biomes only, 1986-2024 (same analysis as figs_original_style.py).
Style aligned with Figs. 1, 2 and 4: driver colours on the loading labels (palettes.py), colour-blind-safe
biome colours (Okabe-Ito) labelled directly at the 2024 end of each trajectory, interpretive axis labels,
print-size fonts for a 190 mm (double-column, Elsevier) figure.
Usage: python3 scripts/py/fig3_pca_v2.py <repo_root> [outdir]"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import palette
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans"})
d = pd.read_csv(f"{root}/data/derived/col11/exposure_biome.csv")
sc = {"Edge area": 150, "Small-sized patches": 50, "Habitat isolation": 5, "Fire frequency": 1}
w = (d[d.biome != "Brazil"].assign(keep=lambda x: x.apply(lambda r: sc[r.driver] == r.threshold, axis=1))
       .query("keep").pivot_table(index=["biome", "year"], columns="driver", values="pct_exposed"))
vars_ = ["Edge area", "Small-sized patches", "Habitat isolation", "Fire frequency"]
key = {"Edge area": "edge", "Small-sized patches": "patch", "Habitat isolation": "isolation", "Fire frequency": "fire"}
X = w[vars_].values; Z = (X - X.mean(0)) / X.std(0, ddof=1)
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
scores = U * S; load = Vt.T; ve = S**2 / (S**2).sum()
if load[0, 0] < 0: scores[:, 0] *= -1; load[:, 0] *= -1        # edge loads positive on PC1
if load[3, 1] > 0: scores[:, 1] *= -1; load[:, 1] *= -1        # keep fire negative on PC2, as in the text
sdf = pd.DataFrame(scores[:, :2], columns=["PC1", "PC2"], index=w.index).reset_index()
bcol = {"Amazon": "#009E73", "Caatinga": "#E69F00", "Cerrado": "#0072B2",
        "Atlantic Forest": "#56B4E9", "Pampa": "#222222", "Pantanal": "#CC79A7"}
fig, ax = plt.subplots(figsize=(18, 12), dpi=100)
fig.subplots_adjust(left=0.08, right=0.97, top=0.97, bottom=0.10)
for bm, g in sdf.groupby("biome"):
    g = g.sort_values("year"); col = bcol[bm]
    ax.plot(g.PC1, g.PC2, color=col, lw=2.2, alpha=0.8, zorder=2)
    a = 0.2 + 0.8 * (g.year - 1986) / (2024 - 1986)
    ax.scatter(g.PC1, g.PC2, s=70, c=[(*matplotlib.colors.to_rgb(col), al) for al in a], edgecolor="none", zorder=3)
    s0 = g.iloc[0]
    ax.scatter(s0.PC1, s0.PC2, s=150, facecolor="white", edgecolor=col, lw=2.2, zorder=4)   # 1986 start
    end = g.iloc[-1]
    ax.annotate("", xy=(end.PC1, end.PC2), xytext=(g.iloc[-3].PC1, g.iloc[-3].PC2),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=28), zorder=4)
    off = {"Amazon": (14, 10), "Caatinga": (18, -20), "Cerrado": (14, -6), "Atlantic Forest": (-6, -40),
           "Pampa": (14, 10), "Pantanal": (14, 0)}[bm]
    ax.annotate(bm, (end.PC1, end.PC2), xytext=off, textcoords="offset points", fontsize=22, color=col,
                fontweight="bold", ha="right" if off[0] < 0 else "left", va="center", zorder=5)
k = 0.8 * min(np.abs(scores[:, 0]).max() / np.abs(load[:, 0]).max(),
              np.abs(scores[:, 1]).max() / np.abs(load[:, 1]).max())
lab_off = {"Edge area": (12, 16), "Small-sized patches": (12, -20), "Habitat isolation": (12, 30),
           "Fire frequency": (14, -6)}
for i, v in enumerate(vars_):
    x, y = load[i, 0] * k, load[i, 1] * k
    ax.annotate("", xy=(x, y), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#444444", lw=2.4,
                                                             mutation_scale=24), zorder=1)
    pal = palette(key[v], 5 if key[v] != "fire" else 4)
    c = pal[-2] if key[v] != "patch" else "#555555"
    t = ax.annotate(v, (x, y), xytext=lab_off[v], textcoords="offset points", fontsize=21, color="#222222",
                    fontweight="bold", ha="left", va="center", zorder=6,
                    bbox=dict(boxstyle="square,pad=0.25", facecolor="white", edgecolor=c, lw=2.5))
ax.axhline(0, color="#bbbbbb", lw=0.9, ls="--", zorder=0); ax.axvline(0, color="#bbbbbb", lw=0.9, ls="--", zorder=0)
ax.set_xlabel(f"PC1 ({ve[0]*100:.1f}%): fragmentation (edge area, small patches, isolation)", fontsize=22, labelpad=10)
ax.set_ylabel(f"PC2 ({ve[1]*100:.1f}%): fire exposure", fontsize=22, labelpad=10)
ax.tick_params(labelsize=19, length=0); ax.grid(color="#ececec"); ax.set_axisbelow(True)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
for s in ["left", "bottom"]: ax.spines[s].set_color("#999999")
# direction cues
ax.annotate("more fragmented →", xy=(0.99, 0.015), xycoords="axes fraction", ha="right", fontsize=18, color="#666666")
ax.annotate("more fire ↓", xy=(0.008, 0.015), xycoords="axes fraction", ha="left", fontsize=18, color="#666666")
# key for trajectories
fig.text(0.70, 0.93, "○ 1986    ● 2024 (arrow)\nPoint opacity increases with year", fontsize=17, color="#444444", va="top")
os.makedirs(out, exist_ok=True)
fig.savefig(f"{out}/fig3_pca_v2.png", dpi=100)
fig.savefig(f"{out}/fig3_pca_v2_300dpi.png", dpi=300)
fig.savefig(f"{out}/fig3_pca_v2.pdf")
print("ok", np.round(ve[:2], 4), np.round(load[:, :2], 2).tolist())
