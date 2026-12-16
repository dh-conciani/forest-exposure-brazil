# Revision checks

Independent Python checks written during the final revision (with AI assistance, see the
manuscript's AI declaration) and reviewed by the authors. They recompute values reported in
the revised manuscript from the files in this repository; they do not modify any input.

| Script | Input | Reproduces |
|---|---|---|
| `pca_threshold_combinations.py` | `data/derived/col11/exposure_biome.csv` | PCA across all 2,000 threshold combinations: PC1 67–75% (fragmentation loadings 0.53–0.61), PC2 23–26% (fire loading 0.97–1.00) |
| `stable_forest_trends.py` | `data/raw/col11/revision/g1_stable_forest_col11_*_v2.csv` | Stable-forest table (1986/2024 percentages, Kendall's tau, BH-adjusted p) → `outputs/col11/tables/table_stable_forest_all_thresholds.csv` |
| `stable_forest_intervals.py` | same as above | Min–max intervals quoted in the Results for the stable-forest mask |

Requirements: Python ≥ 3.10, numpy, scipy.

```bash
python3 analysis/revision_checks/pca_threshold_combinations.py data/derived/col11/exposure_biome.csv
python3 analysis/revision_checks/stable_forest_trends.py data/raw/col11/revision /tmp/stable.json
python3 analysis/revision_checks/stable_forest_intervals.py data/raw/col11/revision
```
