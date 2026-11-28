# IBGE vegetation-type tables, Collection 11

Put here the CSVs exported by `gee/col11/ibge_vegtype/vegtype_tables.py`:

- `ibge2026_vegetation_lookup.csv` (id_class, legenda_1, n_polygons)
- `area_reference_ibge2026_c11.csv`
- `area_edge_ibge2026_c11.csv`
- `area_patch_ibge2026_c11.csv`
- `area_firecount_ibge2026_c11.csv`
- `area_isolation_ibge2026_c11.csv` (when the isolation maps are finished)

Vegetation map: IBGE, *Regiões Fitoecológicas e Outras Áreas*, 2026 technical revision
(`VG_REG_FITO_2026.zip`, released 20 March 2026,
https://geoftp.ibge.gov.br/informacoes_ambientais/vegetacao/vetores/regioes_fitoecologicas_outras_areas/).
It adds Floresta Estacional Sempre-Verde and Refúgios Vegetacionais to the 2019 version.
Classification system: IBGE (2012) *Manual Técnico da Vegetação Brasileira*, 2nd ed.

`scripts/07_forest_type_ranking.R` reads these files when `DEG_COLLECTION=col11`
(ranking year 2024, sensitivity year 2010).
