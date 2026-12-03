# IBGE vegetation-type tables, Collection 11

Put here the CSVs exported by `gee/col11/ibge_vegtype/vegtype_tables.py`
(Colab: `gee/col11/ibge_vegtype/run_vegtype_tables_colab.ipynb`), one file per driver x year:

- `area_reference_ibge2026_c11_<year>.csv`
- `area_edge_ibge2026_c11_<year>.csv`
- `area_patch_ibge2026_c11_<year>.csv`
- `area_firecount_ibge2026_c11_<year>.csv`
- `area_isolation_ibge2026_c11_<year>.csv` (main scenario: source >= 1000 ha, target <= 100 ha;
  class_id = lower distance bound in km x 1000)

with `<year>` = 1986 and 2024. A single file per driver without the year suffix is also read.

`ibge2026_vegetation_lookup.csv` (id_class, legenda_1, label_ibge, color) is versioned here:
legend of the raster `projects/mapbiomas-public/assets/brazil/lulc/collection10/mapbiomas_brazil_collection10_vegetation_ibge_v4`
(pixel value = id_class); forest names title-cased to match `07_forest_type_ranking.R`.

Vegetation map: IBGE, *Regiões Fitoecológicas e Outras Áreas*, 2026 technical revision
(`VG_REG_FITO_2026.zip`, released 20 March 2026,
https://geoftp.ibge.gov.br/informacoes_ambientais/vegetacao/vetores/regioes_fitoecologicas_outras_areas/).
It adds Floresta Estacional Sempre-Verde and Refúgios Vegetacionais to the 2019 version.
Classification system: IBGE (2012) *Manual Técnico da Vegetação Brasileira*, 2nd ed.

`scripts/07_forest_type_ranking.R` reads these files when `DEG_COLLECTION=col11`
(ranking year 2024, sensitivity year 1986).
