# Numbering map: repository files → final manuscript and Supplementary Material

File names in `outputs/` keep the numbering used while the analysis was developed. This table gives
the number used in the revised manuscript and Supplementary Material (numbering by order of first
citation in the manuscript, final as of 18 Dec 2026, checked against the resubmitted manuscript).

## Main figures

| Manuscript | File (`outputs/col11/figures/`) | Script |
|---|---|---|
| Figure 1 (Box 1, fragmentation 1986–2024) | `box1_fragmentation_v2` | `scripts/py/box1_fragmentation_v2.py` |
| Figure 2 (exposure time series) | `fig1_exposure_stacked` | `scripts/py/fig1_exposure_stacked.py` |
| Figure 3 (maps, 2024) | `fig2_maps_v5` | `scripts/py/fig2_maps_v5.py` |
| Figure 4 (PCA) | `fig3_pca_v7` | `scripts/py/fig3_pca_v7.py` |
| Figure 5 (Box 2, IBGE forest types) | `fig4_forest_type_exposure` | `scripts/py/fig4_forest_type_exposure.py` |
| Graphical abstract | `graphical_abstract/Graphical_Abstract.{png,tif,pdf}` | `graphical_abstract/render.sh` |

## Supplementary figures

| Supplementary | File (`outputs/col11/figures/`) |
|---|---|
| Figure S1 (workflow) | `figS1_flowchart_lucid` |
| Figure S2 (forest 1986–2024) | `figS2_forest_1986_2024` |
| Figure S3 (edge age) | `figS4_edge_age` |
| Figure S4 (fragments by size class) | `figS6_fragments` |
| Figure S5 (PCA by biome) | `figS_pca_biomes` |
| Figure S6 (biome rank across thresholds) | `figS3_rank_sensitivity` |
| Figure S7 (correlations, raw and first differences) | `figS2_correlations_raw_vs_diff` |

## Supplementary tables

| Supplementary | Content | File |
|---|---|---|
| Table S1 | forest classes by biome | (text) |
| Table S2 | Collection 9 vs Collection 11 | `outputs/comparison/tableS10_col9_vs_col11_scenario.csv`, `col9_vs_col11_all.csv` |
| Table S3 | land-cover map accuracy | `table_accuracy_col11.csv` (`scripts/py/tableS3_accuracy.py`, from `data/raw/col11/accuracy/`) |
| Table S4 | edge age (≤150 m) | `outputs/col11/tables/tableS9_edge_age_150m.csv` |
| Table S5 | literature evidence for thresholds | (text) |
| Table S6 | fragments containing forest, 1986 and 2024 | `tableS13_fragments_size_class.csv` (+ `S13b`, `S13c`) |
| Table S7 | isolation, all source/target/distance combinations | `tableS6c_isolation_all_params.csv` |
| Table S8 | decomposition of the change in proportion (ln P = ln E − ln F) | `tableS7_denominator_decomposition.csv` |
| Table S9 | annual (non-cumulative) forest area burned | `tableS19_fire_annual.csv` (+ `S19b`) |
| Table S10 | exposure ranking of IBGE forest types (Box 2) | `tableS8a_exposure_by_ibge_vegetation_type.csv`, `tableS8b_ranking_sensitivity.csv` |
| Table S11 | forest under formal protection, 2024 | `tableS18_protected_forest_2024.csv` |
| Table S12 | absolute and relative exposed area intervals | from `data/derived/col11/exposure_biome.csv` |
| Table S13 | trend counts (Mann–Kendall, BH) | `tableS3_trends_mannkendall_sen.csv`, `tableS3b_trend_counts.csv` |
| Table S14 | stable-forest mask, all thresholds | `table_stable_forest_all_thresholds.csv` (`analysis/revision_checks/`), `tableS14_stable_forest.csv` |
| Table S15 | ranking stability across thresholds (Kendall's W) | `tableS6b_rank_stability.csv` (+ `S6a`) |
| Table S16 | correlations, raw and first differences | `tableS5c_correlations_raw_vs_diff.csv` |
| Table S17 | PCA variance and loadings | `tableS5a_pca_variance.csv`, `tableS5b_pca_loadings.csv`, `tableS_pca_biomes_loadings.csv` |
| Table S18 | rates of change, literature-based scenario | `tableS4_rates_scenario.csv` |
| Table S19 | minimum mapping unit sensitivity | `tableS15_mmu_from_lsmetrics.csv` |

All table files are in `outputs/col11/tables/` unless stated otherwise.
