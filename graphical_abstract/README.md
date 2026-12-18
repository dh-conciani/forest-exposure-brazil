# Graphical abstract (PECON, 5:2)

Final graphical abstract of the revised manuscript (version v122, 18 Dec 2026):
`Graphical_Abstract.{png,tif,pdf}`, 3000 × 1200 px (5:2), TIFF at 300 dpi with LZW compression.

## Reproduce

```bash
bash graphical_abstract/render.sh /tmp/ga            # headless Chrome/Chromium, 1000 × 400 CSS px at scale 3
python3 graphical_abstract/to_tif_pdf.py /tmp/ga     # TIFF (300 dpi, LZW) and PDF
```

The rendered PNG is identical, pixel by pixel, to the file submitted to the journal.

## Contents

- `source/graphical_abstract.html`: the layout (HTML/CSS/inline SVG). The text, the range bars and the
  biome cards are written in this file.
- `source/st0.png`–`st3.png`: 3D map stacks of each driver (edge, patch, isolation, fire), from the
  national 2 km rasters in `data/raw/col11/fig2_rasters/`.
- `source/forestbase.png`: forest cover in 2024 (`fig2_national_forest_2024.tif`), drawn by `provenance/forest.py`.
- `source/fraggrid2.png`: change in the number of native-vegetation fragments containing forest per
  10 km cell, 1986–2024 (`data/raw/col11/fragments/fragments_forest_grid10km.csv`), drawn by `provenance/grid.py`
  on the biome outlines of `data/raw/biome/biomes_ibge2019_simplified.gpkg` (`provenance/gpkg2svg.py` → `biomes.json`).
- `provenance/build_v112.py`, `provenance/build_p19.py`: scripts that wrote the HTML during the design
  iterations. They are kept as a record; they use the temporary paths of that session and are not
  needed to reproduce the figure.

## Sources of the numbers

| Statement | Source |
|---|---|
| Thresholds (≤30 to ≤1,000 m; ≤5 to ≤100 ha; ≥0.5 to ≥10 km; ≥1 to ≥10 fires) | Methods; `README.md` of the repository |
| Brazil: +41% native fragments with forest (1.6 → 2.3 million); −39% mean forest per fragment (288 → 175 ha) | `outputs/col11/tables/tableS13_fragments_size_class.csv` (+ `S13b`, `S13c`); `scripts/py/box1_fragmentation_v2.py` |
| Cerrado: +273k fragments (+64%); mean forest per fragment 116 → 55 ha | same as above |
| Amazon: 21 Mha burned at least once, 63% of all burned forest; Pantanal: 34% burned (Brazil 8%) | `data/derived/col11/exposure_biome.csv` (fire ≥1, 2024) |
| Pampa: 23–92% of forest in edge area (≤30 m to ≤1 km), 2024 | `data/derived/col11/exposure_biome.csv` |
| Caatinga: edge area +2 to +13 percentage points since 1986 | `data/derived/col11/exposure_biome.csv` (1986 vs 2024) |
| Atlantic Forest: edge 28–94%, small patches 5–21%, isolation 6–15% in 2024 | `data/derived/col11/exposure_biome.csv` |

`scripts/13_graphical_abstract.R` draws an earlier design and is superseded by this folder.
