# Forest exposure to degradation drivers in Brazil (1986–2024): analysis compendium

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25399466.svg)](https://doi.org/10.5281/zenodo.25399466)

Code and data to reproduce the tables, statistics and figures of

> Conciani, D. E., et al. *Tracking the decline: Four decades of forest exposure to degradation drivers in Brazil.*
> Perspectives in Ecology and Conservation (revised manuscript PECON-D-26-00178).

This repository (branch `main`) contains exactly what was run for the revised paper. The paper uses
**MapBiomas Land Use and Land Cover Collection 11** and **MapBiomas Fire Collection 5**, analyzed for
1986–2024. The operational code of the MapBiomas Degradation Module, from which the multi-threshold
maps and statistics are derived, is maintained separately at
<https://github.com/mapbiomas/brazil-degradation>; the maps and statistics are available on the
MapBiomas platform (<https://bit.ly/mapbiomas-degradation>).

## What is measured

The study quantifies **forest exposure to four degradation drivers**, not degradation itself
(no biomass, structure or biodiversity data are used). For each biome and year we compute the
percentage of forest area that is:

| Driver | Operational definition | Thresholds | Literature-based scenario |
|---|---|---|---|
| Edge area | forest pixel within *d* m of an anthropogenic pixel (30 m grid) | ≤ 30, 60, 90, 120, 150, 300, 600, 1000 m | ≤ 150 m |
| Small-sized patches | forest pixel inside a native-vegetation fragment (8-neighbour) of area ≤ *a* ha | ≤ 5, 10, 25, 50, 100 ha | ≤ 50 ha |
| Habitat isolation | forest pixel in a target fragment ≤ 100 ha located ≥ *k* km from a source fragment ≥ 1,000 ha (100 m grid) | ≥ 0.5, 1, 2, 5, 10 km | ≥ 5 km |
| Fire frequency | forest pixel burned ≥ *n* times since 1985 (cumulative) | ≥ 1 … 10 fires | ≥ 1 fire |

Forest = MapBiomas Collection 11 classes 3 (forest formation), 5 (mangrove), 6 (floodable forest)
and 49 (wooded sandbank vegetation) in the same year. All 2,000 threshold combinations
(8 × 5 × 5 × 10) are analyzed; the scenario column is the reference used in the PCA and rankings.

## Workflow

| Step | Software | Where |
|---|---|---|
| Edge area, fire frequency, area tabulation | Google Earth Engine (JavaScript and Python APIs, Colab) | `gee/col11/`; MapBiomas Degradation Module tables in `data/raw/col11/` |
| Habitat isolation (three-step pipeline, 100 m) | Google Earth Engine (Python API, Colab) | `gee/col11/isolation_3step/`, `gee/col11/isolation_pipeline/` |
| Patch size and fragment counts | GRASS GIS + LSMetrics (`r.stats -a -c`), aggregated in Python with DuckDB | `lsmetrics/COL11_FOR_PAPER/` |
| Stable-forest mask, minimum mapping unit, annual fire, protected forest, IBGE forest types | Google Earth Engine (Python API, Colab) | `gee/col11/revision_runs/`, `gee/col11/protected_forest/`, `gee/col11/ibge_vegtype/` |
| Statistics (Mann–Kendall, Sen's slope, BH correction, correlations, PCA, Kendall's W, decomposition) | R (package versions pinned with `renv`) | `run_all.R`, `scripts/*.R`, `R/utils.R` |
| Final figures | Python (matplotlib) and R (ggplot2) | `scripts/py/`, `scripts/*.R` |
| Independent checks of values quoted in the revision | Python | `analysis/revision_checks/` |

A detailed flowchart (inputs, versions, masks, projections and parameters) is in
[`docs/workflow.md`](docs/workflow.md) and in Supplementary Figure S1.

## Reproduce

Requirements: R ≥ 4.3 (tested with R 4.3.3; exact package versions in `renv.lock`) and Python ≥ 3.10
for the figure, table and fragment scripts (`pip install -r requirements.txt`). The GEE steps
need a Google Earth Engine account; their outputs are already stored in `data/raw/`, so the
statistics and figures can be reproduced without GEE or GRASS.

```r
# from the repository root (open forest-exposure-brazil.Rproj in RStudio, or setwd())
install.packages("renv")
renv::restore()          # installs the exact package versions in renv.lock
source("run_all.R")      # Collection 11 (default); writes data/derived/col11/ and outputs/col11/
```

or from a terminal: `Rscript run_all.R`. Every script runs in a clean environment and reads its
inputs from disk.

Final figures (from the repository root):

| Manuscript | Command | Output (`outputs/col11/figures/`) |
|---|---|---|
| Figure 1 (Box 1) | `python3 scripts/py/box1_fragmentation_v2.py . data/raw/col11/fragments/fragments_forest_grid10km.csv data/raw/col11/fig2_rasters` | `box1_fragmentation_v2` |
| Figure 2 | `python3 scripts/py/fig1_exposure_stacked.py .` | `fig1_exposure_stacked` |
| Figure 3 | `python3 scripts/py/fig2_maps_v5.py . data/raw/col11/fig2_rasters` | `fig2_maps_v5` |
| Figure 4 | `python3 scripts/py/fig3_pca_v7.py .` | `fig3_pca_v7` |
| Figure 5 (Box 2) | `python3 scripts/py/fig4_forest_type_exposure.py .` | `fig4_forest_type_exposure` |
| Graphical abstract | `bash graphical_abstract/render.sh` (see [`graphical_abstract/README.md`](graphical_abstract/README.md)) | `graphical_abstract/` |
| Supplementary Table S3 | `python3 scripts/py/tableS3_accuracy.py .` | `outputs/col11/tables/table_accuracy_col11.csv` |

The national 2 km rasters and 30 m insets read by Figures 1 and 3 (`data/raw/col11/fig2_rasters/`) were
exported from GEE by `gee/col11/fig2_maps/fig2_maps.py`. Running these five commands on release v1.0.0
reproduces the figures in `outputs/col11/figures/` pixel by pixel. The 600 dpi TIFFs submitted to the
journal were rendered from the PDFs.

File names keep the numbering used while the analysis was developed; the correspondence with the
final manuscript and Supplementary Material is given in [`docs/numbering_map.md`](docs/numbering_map.md).

## Repository layout

```
forest-exposure-brazil/
├── run_all.R, R/utils.R, scripts/       R pipeline (configuration, helpers, numbered scripts)
├── scripts/py/                          final figure scripts and palettes
├── analysis/revision_checks/            independent checks of values quoted in the revision
├── gee/col11/                           GEE scripts and Colab notebooks used for Collection 11
├── gee/submitted_col9/                  GEE scripts of the submitted version (Collection 9)
├── lsmetrics/COL11_FOR_PAPER/           GRASS GIS + LSMetrics fragment counts (DuckDB aggregation)
├── data/raw/col11/                      Degradation Module tables, isolation, revision runs, fragments
├── data/raw/biome, data/raw/ibge_vegetation   inputs of the submitted version (Collection 9)
├── data/derived/<collection>/           tidy tables produced by scripts/01_prepare_exposure.R
├── outputs/col11/                       tables and figures of the revised paper
├── outputs/col9/, outputs/comparison/   submitted version and Collection 9 vs 11 comparison
└── docs/                                workflow, numbering map, GEE run notes
```

## Submitted version (Collection 9)

The submitted manuscript used MapBiomas Collection 9 (1986–2022) and Fire Collection 3. Those
inputs and scripts are kept for transparency (`DEG_COLLECTION=col9 Rscript run_all.R`), and
`scripts/10_compare_collections.R` compares both collections (`outputs/comparison/`,
Supplementary Table S2 of the revised paper). The main text of the revised paper describes only
Collection 11.

## Fragment metrics

Patch size, fragment counts and fragment area follow the fragment-area algorithm of LSMetrics
(8-neighbour clumps of native vegetation, summed area), adapted for all of Brazil at 30 m in the
MapBiomas Degradation Module and in `lsmetrics/COL11_FOR_PAPER/`:

Niebuhr, B. B. S., et al. (2018). Landscape Metrics (LSMetrics): a spatially explicit tool for
calculating connectivity and other ecologically-scaled landscape metrics.
<https://github.com/LEEClab/LS_METRICS>

## Data availability

Maps and statistics: MapBiomas Degradation Module (<https://bit.ly/mapbiomas-degradation>;
code: <https://github.com/mapbiomas/brazil-degradation>). The inputs in `data/raw/` are the exact
exports used in the paper.

## How to cite

Cite the article and the archived release of this repository: version 1.0.0, Zenodo,
<https://doi.org/10.5281/zenodo.25399466>. Citation metadata are in [`CITATION.cff`](CITATION.cff)
and [`.zenodo.json`](.zenodo.json).

## License

Code: MIT. Data: CC-BY 4.0 (MapBiomas).
