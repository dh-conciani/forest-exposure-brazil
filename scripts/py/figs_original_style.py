"""Revised Figs. 1, 3 and 4 redrawn in the art and pixel size of the submitted figures,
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

# ---------------- Fig. 1: stacked exclusive classes ----------------
def excl(sub, thr, increasing):
    """cumulative -> exclusive classes. increasing=True: cum(t) grows with t (edge, patches)."""
    w = sub.pivot(index="year", columns="threshold", values="pct_exposed")[thr]
    if increasing:
        e = w.diff(axis=1); e[thr[0]] = w[thr[0]]
    else:
        e = w - w.shift(-1, axis=1); e[thr[-1]] = w[thr[-1]]
    return e.clip(lower=0)
specs = [
 ("Edge area", "a)", "Edge Area\nin meters", "Edge Area",
  [30,60,90,120,150,300,600,1000], True,
  ["1-30","31-60","61-90","91-120","121-150","151-300","301-600","601-1000"]),
 ("Small-sized patches", "b)", "Small-Sized Patches\nin hectares", "Small-Sized Patches",
  [5,10,25,50,100], True, ["1-5","6-10","11-25","26-50","51-100"]),
 ("Habitat isolation", "c)", "Habitat Isolation\nin kilometers", "Habitat Isolation",
  [0.5,1,2,5,10], False, ["0.5-<1","1-<2","2-<5","5-<10","≥10"]),
 ("Fire frequency", "d)", "Fire Frequency\n(times, 1985-2024)", "Fire Frequency",
  [1,2,3,4], False, ["1","2","3","4+"]),
]
fig = plt.figure(figsize=(18, 20.48), dpi=100)
L, R, T, B = 0.06, 0.72, 0.955, 0.03
ncol, nrow = 7, 4; cw = (R-L)/ncol; rh = (T-B)/nrow
for r, (drv, tag, ltitle, rtitle, thr, inc, labs) in enumerate(specs):
    sev = list(range(len(thr)))
    if inc: sev = sev[::-1]          # small distances / small patches = most severe
    key = {"Edge area": "edge", "Small-sized patches": "patch", "Habitat isolation": "isolation",
           "Fire frequency": "fire"}[drv]
    pal = palette(key, len(thr))
    colors = [pal[s] for s in sev]
    for c, bm in enumerate(BIOMES):
        ax = fig.add_axes([L+c*cw+0.004, T-(r+1)*rh+0.025, cw-0.008, rh-0.03])
        sub = d[(d.driver == drv) & (d.biome == bm)]
        if drv == "Fire frequency":
            w = sub.pivot(index="year", columns="threshold", values="pct_exposed")
            e = pd.DataFrame({1: w[1]-w[2], 2: w[2]-w[3], 3: w[3]-w[4], 4: w[4]})
        else:
            e = excl(sub, thr, inc)
        # stack most severe at the bottom
        order = np.argsort(sev)[::-1]
        ax.stackplot(e.index, *[e.iloc[:, i].values for i in order],
                     colors=[colors[i] for i in order], linewidth=0)
        ax.set_ylim(0, 100); ax.set_xlim(1986, 2024)
        ax.set_xticks([1986, 2024]); ax.tick_params(axis="x", labelsize=15, length=0, pad=6)
        for lab, ha in zip(ax.get_xticklabels(), ["left", "right"]): lab.set_ha(ha)
        ax.set_yticks([0,25,50,75,100]); ax.set_yticks([12.5,37.5,62.5,87.5], minor=True)
        ax.grid(axis="y", which="both", color="#ebebeb", linewidth=1); ax.set_axisbelow(True)
        for s in ["top","right","bottom"]: ax.spines[s].set_visible(False)
        ax.spines["left"].set_visible(c > 0); ax.spines["left"].set_color("#dddddd")
        ax.tick_params(axis="y", length=0, labelsize=15, labelcolor="#4d4d4d", labelleft=(c == 0))
        if r == 0: ax.set_title(bm.replace("Atlantic Forest", "Atlantic\nForest"), fontsize=31, pad=10)
    fig.text(0.745, T-r*rh-rh*0.45, rtitle, rotation=90, fontsize=27, ha="center", va="center")
    fig.text(0.775, T-r*rh-0.03, tag, fontsize=36, va="top")
    hand = [Patch(facecolor=colors[i], edgecolor="none") for i in np.argsort(sev)[::-1]][::-1]
    hlabs = [labs[i] for i in np.argsort(sev)[::-1]][::-1]
    if inc: hand, hlabs = hand[::-1], hlabs[::-1]
    lg = fig.legend(hand[::-1] if not inc else hand, hlabs[::-1] if not inc else hlabs,
                    title=ltitle, loc="upper left", bbox_to_anchor=(0.815, T-r*rh-0.015),
                    frameon=False, fontsize=17, title_fontsize=22, handlelength=1.8,
                    handleheight=1.8, labelspacing=0.5)
    lg._legend_box.align = "left"
fig.text(0.012, (T+B)/2, "% of forests exposed to degradation driver", rotation=90,
         fontsize=29, va="center")
fig.savefig(f"{out}/fig1_exposure_stacked.png", dpi=100); fig.savefig(f"{out}/fig1_exposure_stacked.pdf"); plt.close(fig)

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
