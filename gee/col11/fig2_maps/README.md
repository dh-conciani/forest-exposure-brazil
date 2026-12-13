# Fig. 2 (mapas, Col. 11, 2024)

`fig2_maps.py` exporta para `Drive/PAPER-DEGRAD-COL11/`:
- `fig2_national_<edge|patch|isolation|fire>_2024.tif`: grade de ~2 km (0,018°), bandas `cls` (classe modal entre os pixels de floresta expostos), `pct` (% da floresta da célula exposta) e `biome`.
- `fig2_inset_<driver>_2024.tif`: recortes de ~25 × 20 km a 30 m (`cls`; 255 = não floresta).

Rodar `inspect()` antes de `export_all()`. A figura é montada por `scripts/py/fig2_maps.py`.
