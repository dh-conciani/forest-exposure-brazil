"""Supplementary Table S13 and Figure S6: forest fragments by size class (Collection 11).

Supporting description of fragmentation, NOT a fifth exposure driver (R2-5.4, R2-2.3,
R2-9.1, R1-17). Fragments are 8-neighbour clumps of ALL native-vegetation classes at 30 m
(the unit of the small-patch driver, LSMetrics fragment-area algorithm, Niebuhr et al. 2018);
only fragments holding forest (classes 3, 5, 6, 49) are counted, and forest area is the area
of those classes inside them. Size = native area of the fragment inside the biome
(size_basis = inside_territory), which reproduces the earlier count table exactly and, at the
50 ha bound, the small-patch exposure of exposure_biome.csv (check printed below).

Input : data/raw/col11/fragments/fragments_forest_size_class.csv
        (lsmetrics/COL11_FOR_PAPER, LSMETRICS server, 1986-2024)
Output: outputs/col11/tables/tableS13_fragments_size_class.csv     (11 classes, every year)
        outputs/col11/tables/tableS13b_fragments_summary.csv       (supplement table, 1986/2024)
        outputs/col11/tables/tableS13c_fragments_trends.csv        (Mann-Kendall / Sen, BH)
        outputs/col11/figures/figS6_fragments.png                   (art of Figs. 1, 3, 4)
Usage : python3 scripts/py/figS6_fragments.py <repo_root>
"""
import os, sys, math, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

root = sys.argv[1] if len(sys.argv) > 1 else "."
tab, fig_dir = f"{root}/outputs/col11/tables", f"{root}/outputs/col11/figures"
plt.rcParams.update({"font.family": "Liberation Sans", "axes.edgecolor": "#cccccc"})
RdPu = ["#fff7f3", "#fde0dd", "#fcc5c0", "#fa9fb5", "#f768a1", "#dd3497", "#ae017e", "#7a0177", "#49006a"]
BIOMES = ["Brazil", "Amazon", "Caatinga", "Cerrado", "Atlantic Forest", "Pampa", "Pantanal"]
TERR = {1: "Brazil", 2: "Amazon", 3: "Caatinga", 4: "Cerrado", 5: "Atlantic Forest", 6: "Pampa", 7: "Pantanal"}
Y0, Y1 = 1986, 2024
UPPER = [0.5, 1, 5, 10, 50, 100, 500, 1000, 5000, 10000, np.inf]   # upper bound of size_order 1..11 (ha)

d = pd.read_csv(f"{root}/data/raw/col11/fragments/fragments_forest_size_class.csv")
d = d[(d.size_basis == "inside_territory") & d.year.between(Y0, Y1)].copy()
d["biome"] = d.territory_id.map(TERR)
assert d.biome.notna().all() and d.year.nunique() == Y1 - Y0 + 1

# Fragments <0.5 ha (below the MapBiomas minimum mapping area) are left out of every count
# and area summary; they are kept only for the minimum-mapping-unit sensitivity table (S12, ex-S15).
d_all = d.copy()
d = d[d.size_order >= 2].copy()

# coarse groups for the figure / supplement table (bounds = paper thresholds 5, 10, 50, 100 ha)
GROUPS = ["0.5–<1 ha", "1–<5", "5–<10", "10–<50", "50–<100", "100–<1,000", "≥1,000 ha"]
gmap = {1: 0, 2: 0, 3: 1, 4: 2, 5: 3, 6: 4, 7: 5, 8: 5, 9: 6, 10: 6, 11: 6}
d["group"] = d.size_order.map(gmap)

# ---- Table S13 (full classes, every year) ----
full = d.assign(pct_fragments=lambda x: 100 * x.n_fragments_forest / x.groupby(["biome", "year"]).n_fragments_forest.transform("sum"),
                pct_forest_area=lambda x: 100 * x.forest_area_ha / x.groupby(["biome", "year"]).forest_area_ha.transform("sum"))
full = full[["biome", "year", "size_class", "size_order", "n_fragments", "n_fragments_forest",
             "pct_fragments", "forest_area_ha", "pct_forest_area", "total_area_ha"]].rename(
    columns={"n_fragments": "n_native_fragments", "total_area_ha": "native_area_ha"})
full["biome"] = pd.Categorical(full.biome, BIOMES)
full.sort_values(["biome", "year", "size_order"]).to_csv(f"{tab}/tableS13_fragments_size_class.csv", index=False)

# ---- Table S15 (minimum-mapping-unit sensitivity, replaces the GEE G4 run) ----
# % of forest in fragments <50 ha with all fragments, without <0.5 ha and without <1 ha
# (excluded fragments also leave the denominator). The GEE patch-size product has no
# fragments <0.5 ha, so the exposure values match the "without <0.5 ha" column.
s15 = []
for (b, y), x in d_all[d_all.year.isin([1986, 2010, 2024])].groupby(["biome", "year"]):
    x = x.groupby("size_order").forest_area_ha.sum()
    F, s50, a, c = x.sum(), x.loc[1:5].sum(), x.loc[1], x.loc[1:2].sum()
    s15.append([b, y, 100 * s50 / F, 100 * (s50 - a) / (F - a), 100 * (s50 - c) / (F - c)])
s15 = pd.DataFrame(s15, columns=["biome", "year", "all_pct", "no_lt0.5_pct", "no_lt1_pct"]).round(2)
s15["biome"] = pd.Categorical(s15.biome, BIOMES)
s15.sort_values(["biome", "year"]).to_csv(f"{tab}/tableS15_mmu_from_lsmetrics.csv", index=False)

# ---- annual series ----
def agg(g):
    nf, F = g.n_fragments_forest.sum(), g.forest_area_ha.sum()
    so = g.size_order
    return pd.Series({
        "n_native": g.n_fragments.sum(), "n_forest": nf, "forest_ha": F,
        "mean_forest_ha": F / nf,
        "pct_n_lt1": 100 * g.n_fragments_forest[so <= 2].sum() / nf,
        "pct_F_lt1": 100 * g.forest_area_ha[so <= 2].sum() / F,
        "pct_n_le50": 100 * g.n_fragments_forest[so <= 5].sum() / nf,
        "pct_F_le50": 100 * g.forest_area_ha[so <= 5].sum() / F,
        "pct_F_ge1000": 100 * g.forest_area_ha[so >= 9].sum() / F,
        "n_ge1000": g.n_fragments_forest[so >= 9].sum(),
        # share of the small-patch exposure (<=50 ha) held by fragments 0.5-<1 ha (R2-2.3, R2-5.4)
        "pct_le50_in_lt1": 100 * g.forest_area_ha[so <= 2].sum() / g.forest_area_ha[so <= 5].sum(),
    })
S = d.groupby(["biome", "year"]).apply(agg, include_groups=False).reset_index()

# consistency with the small-patch exposure (<=50 ha) of the exposure pipeline
try:
    e = pd.read_csv(f"{root}/data/derived/col11/exposure_biome.csv")
    e = e[(e.driver == "Small-sized patches") & (e.threshold == 50)][["biome", "year", "pct_exposed", "area_forest_ha"]]
    chk = S.merge(e, on=["biome", "year"])
    print("check vs exposure (<=50 ha): max |diff| p.p. =", round((chk.pct_F_le50 - chk.pct_exposed).abs().max(), 3),
          "| forest area ratio range:", round((chk.forest_ha / chk.area_forest_ha).min(), 4), "-",
          round((chk.forest_ha / chk.area_forest_ha).max(), 4))
except FileNotFoundError:
    pass

# ---- Mann-Kendall + Sen (normal approximation with tie correction), BH ----
def mk(y):
    y = np.asarray(y, float); n = len(y)
    s = sum(np.sign(y[j] - y[i]) for i in range(n - 1) for j in range(i + 1, n))
    _, c = np.unique(y, return_counts=True)
    var = (n * (n - 1) * (2 * n + 5) - sum(t * (t - 1) * (2 * t + 5) for t in c)) / 18
    z = 0 if s == 0 else (s - np.sign(s)) / math.sqrt(var)
    p = math.erfc(abs(z) / math.sqrt(2))
    slopes = [(y[j] - y[i]) / (j - i) for i in range(n - 1) for j in range(i + 1, n)]
    return s / (n * (n - 1) / 2), p, float(np.median(slopes))
rows = []
G = d.groupby(["biome", "group", "year"]).n_fragments_forest.sum().reset_index()
for (b, g), x in G.groupby(["biome", "group"]):
    x = x.sort_values("year"); tau, p, sen = mk(x.n_fragments_forest)
    rows.append(dict(biome=b, series=f"n forest fragments {GROUPS[g]}", tau=tau, p=p, sen_per_yr=sen,
                     v1986=x.n_fragments_forest.iloc[0], v2024=x.n_fragments_forest.iloc[-1]))
for v in ["n_forest", "mean_forest_ha", "pct_F_ge1000"]:
    for b, x in S.groupby("biome"):
        x = x.sort_values("year"); tau, p, sen = mk(x[v])
        rows.append(dict(biome=b, series=v, tau=tau, p=p, sen_per_yr=sen, v1986=x[v].iloc[0], v2024=x[v].iloc[-1]))
T = pd.DataFrame(rows)
o = np.argsort(T.p.values); m = len(T); q = T.p.values[o] * m / np.arange(1, m + 1)
T.loc[T.index[o], "p_bh"] = np.minimum.accumulate(q[::-1])[::-1].clip(max=1)
T["trend"] = np.where(T.p_bh >= 0.05, "none", np.where(T.tau > 0, "increase", "decrease"))
T.to_csv(f"{tab}/tableS13c_fragments_trends.csv", index=False)

# ---- Table S13b: supplement table (1986 / 2024) ----
w = S[S.year.isin([Y0, Y1])].pivot(index="biome", columns="year")
out = pd.DataFrame(index=BIOMES)
out["forest fragments 1986 (thousand)"] = w[("n_forest", Y0)] / 1e3
out["forest fragments 2024 (thousand)"] = w[("n_forest", Y1)] / 1e3
out["change (%)"] = 100 * (w[("n_forest", Y1)] / w[("n_forest", Y0)] - 1)
out["mean forest per fragment 1986 (ha)"] = w[("mean_forest_ha", Y0)]
out["mean forest per fragment 2024 (ha)"] = w[("mean_forest_ha", Y1)]
for k, lab in [("pct_n_lt1", "fragments 0.5–<1 ha (%)"), ("pct_F_lt1", "forest in fragments 0.5–<1 ha (%)"),
               ("pct_n_le50", "fragments <50 ha (%)"), ("pct_F_le50", "forest in fragments <50 ha (%)"),
               ("pct_F_ge1000", "forest in fragments ≥1,000 ha (%)")]:
    out[f"{lab} 1986"] = w[(k, Y0)]; out[f"{lab} 2024"] = w[(k, Y1)]
out["share of <50 ha forest in fragments 0.5–<1 ha, 2024 (%)"] = w[("pct_le50_in_lt1", Y1)]
out["native fragments 2024 holding forest (%)"] = 100 * w[("n_forest", Y1)] / w[("n_native", Y1)]
# forest-only vs mixed fragments (lsmetrics/COL11_FOR_PAPER/04_forest_purity.py), fragments <50 ha
pf = f"{root}/data/raw/col11/fragments/fragments_forest_purity.csv"
if os.path.exists(pf):
    P = pd.read_csv(pf)
    P = P[(P.year == Y1) & P.size_order.between(2, 5) & (((P.level == "country") & (P.territory_id == 1)) |
                                                  ((P.level == "biome") & P.territory_id.between(2, 7)))]
    P["biome"] = P.territory_id.map({1: "Brazil", 2: "Amazon", 3: "Caatinga", 4: "Cerrado",
                                     5: "Atlantic Forest", 6: "Pampa", 7: "Pantanal"})
    g, fo = P.groupby("biome"), P[P.purity_order == 1].groupby("biome")
    out["fragments <50 ha made only of forest, 2024 (%)"] = 100 * fo.n_fragments.sum() / g.n_fragments.sum()
    out["forest in fragments <50 ha that lies in forest-only fragments, 2024 (%)"] = 100 * fo.forest_area_ha.sum() / g.forest_area_ha.sum()
out.round(2).rename_axis("biome").to_csv(f"{tab}/tableS13b_fragments_summary.csv")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(out.round(1).T.to_string())

# ---- Figure S6 (art of Figs. 1, 3, 4: Liberation Sans, RdPu, biome columns) ----
gcol = [RdPu[i] for i in np.linspace(8, 2, len(GROUPS)).round().astype(int)]   # darkest = smallest
fig = plt.figure(figsize=(18, 17), dpi=100)
L, R, T0, B = 0.085, 0.75, 0.935, 0.045
ncol = 7; cw = (R - L) / ncol
rows_h = [0.29, 0.29, 0.27]; gap = 0.035
tops = [T0, T0 - rows_h[0] - gap, T0 - rows_h[0] - rows_h[1] - 2 * gap]

def style(ax, c, ylabels=True):
    for s in ["top", "right", "bottom"]: ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(c > 0); ax.spines["left"].set_color("#dddddd")
    ax.grid(axis="y", color="#ebebeb", linewidth=1); ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, labelsize=14, labelcolor="#4d4d4d", labelleft=ylabels)
    ax.tick_params(axis="x", length=0, labelsize=14, pad=6)

# (a) number of forest fragments by size group (thousands), stacked; free y per biome
for c, bm in enumerate(BIOMES):
    ax = fig.add_axes([L + c * cw + 0.024, tops[0] - rows_h[0] + 0.02, cw - 0.03, rows_h[0] - 0.02])
    x = G[G.biome == bm].pivot(index="year", columns="group", values="n_fragments_forest").reindex(columns=range(7)).fillna(0) / 1e3
    ax.stackplot(x.index, *[x[g].values for g in range(7)], colors=gcol, linewidth=0)
    ax.set_xlim(Y0, Y1); ax.set_xticks([Y0, Y1])
    for lab, ha in zip(ax.get_xticklabels(), ["left", "right"]): lab.set_ha(ha)
    top = x.sum(axis=1).max(); ax.set_ylim(0, top * 1.08)
    style(ax, c); ax.spines["left"].set_visible(True)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    chg = 100 * (x.sum(axis=1).iloc[-1] / x.sum(axis=1).iloc[0] - 1)
    ax.text(0.03, 0.97, f"{chg:+.0f}%", transform=ax.transAxes, fontsize=15, va="top", color="#333333")
    ax.set_title(bm.replace("Atlantic Forest", "Atlantic\nForest"), fontsize=28, pad=10)
fig.text(0.022, tops[0] - rows_h[0] / 2, "Forest fragments\n(thousands)", rotation=90, fontsize=22, va="center", ha="center")

# (b) share of fragments vs share of forest area by size group, 1986 and 2024 (stacked 0-100)
bars = [("Fragments", Y0), ("Fragments", Y1), ("Forest area", Y0), ("Forest area", Y1)]
H = d[d.year.isin([Y0, Y1])].groupby(["biome", "year", "group"])[["n_fragments_forest", "forest_area_ha"]].sum()
for c, bm in enumerate(BIOMES):
    ax = fig.add_axes([L + c * cw + 0.024, tops[1] - rows_h[1] + 0.035, cw - 0.03, rows_h[1] - 0.035])
    for i, (meas, yr) in enumerate(bars):
        col = "n_fragments_forest" if meas == "Fragments" else "forest_area_ha"
        v = H.loc[(bm, yr)][col].reindex(range(7)).fillna(0); v = 100 * v / v.sum()
        xpos = i + (0.35 if i >= 2 else 0); bottom = 0
        for g in range(7):
            ax.bar(xpos, v[g], bottom=bottom, color=gcol[g], width=0.8, linewidth=0); bottom += v[g]
    ax.set_ylim(0, 100); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks([0, 1, 2.35, 3.35], ["86", "24", "86", "24"])
    ax.text(0.5, -0.115, "Count", transform=ax.get_xaxis_transform(), ha="center", fontsize=14, color="#4d4d4d")
    ax.text(2.85, -0.115, "Area", transform=ax.get_xaxis_transform(), ha="center", fontsize=14, color="#4d4d4d")
    style(ax, c, ylabels=(c == 0))
fig.text(0.022, tops[1] - rows_h[1] / 2, "% of fragments (count) / % of forest (area)", rotation=90, fontsize=22, va="center", ha="center")

# (c) cumulative forest area in fragments <= X ha, 1986 vs 2024, paper thresholds marked
CUM = d[d.year.isin([Y0, Y1])].groupby(["biome", "year", "size_order"]).forest_area_ha.sum()
xs = np.array(UPPER[:7])   # cumulative up to 1,000 ha
for c, bm in enumerate(BIOMES):
    ax = fig.add_axes([L + c * cw + 0.024, tops[2] - rows_h[2] + 0.03, cw - 0.03, rows_h[2] - 0.03])
    for thr in (5, 10, 50, 100):
        ax.axvline(thr, color="#bbbbbb", lw=1, ls="--", zorder=1)
    for yr, colr, lw in ((Y0, RdPu[4], 2.2), (Y1, RdPu[8], 2.6)):
        v = CUM.loc[(bm, yr)].reindex(range(1, 12)).fillna(0)
        cum = 100 * v.cumsum().values[:7] / v.sum(); ymax_c = max(cum.max(), locals().get("ymax_c", 0))
        ax.plot(xs, cum, color=colr, lw=lw, marker="o", ms=4, zorder=3)
    ax.set_xscale("log"); ax.set_xlim(0.4, 1300)
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1k"])
    ax.set_ylim(0, max(1, ymax_c) * 1.1); del ymax_c
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))
    style(ax, c); ax.spines["left"].set_visible(True)
fig.text(0.022, tops[2] - rows_h[2] / 2, "% of forest in fragments ≤ X ha", rotation=90, fontsize=22, va="center", ha="center")
fig.text((L + R) / 2, 0.008, "Fragment size X (ha, log scale; dashed: 5, 10, 50, 100 ha thresholds)", ha="center", fontsize=18)

for k, tag in enumerate(["a)", "b)", "c)"]):
    fig.text(0.775, tops[k] - 0.01, tag, fontsize=34, va="top")
hand = [Patch(facecolor=gcol[g], edgecolor="none") for g in range(7)]
lg = fig.legend(hand, GROUPS, title="Fragment size", loc="upper left", bbox_to_anchor=(0.81, tops[0] - 0.005),
                frameon=False, fontsize=16, title_fontsize=20, handlelength=1.8, handleheight=1.8, labelspacing=0.5)
lg._legend_box.align = "left"
lg2 = fig.legend([Line2D([], [], color=RdPu[4], lw=2.2, marker="o", ms=5), Line2D([], [], color=RdPu[8], lw=2.6, marker="o", ms=5)],
                 [str(Y0), str(Y1)], title="Year", loc="upper left", bbox_to_anchor=(0.81, tops[2] - 0.005),
                 frameon=False, fontsize=16, title_fontsize=20)
lg2._legend_box.align = "left"
fig.savefig(f"{fig_dir}/figS6_fragments.png", dpi=100)
fig.savefig(f"{fig_dir}/figS6_fragments_300dpi.png", dpi=300); plt.close(fig)
print("ok")
