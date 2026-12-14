# Mapa de numeração: arquivos do repositório → Supplementary / Manuscript (C24)

Os nomes de arquivo em `outputs/col11/` mantêm a numeração antiga (rodadas anteriores). Esta tabela
dá o número final usado no Supplementary Material revisado.

| Arquivo (outputs/col11/) | Número final |
|---|---|
| tables/tableS9_edge_age_150m.csv | Table S3 |
| tables/tableS3_trends_mannkendall_sen.csv (+ S3b contagens) | Table S6 |
| tables/tableS5a/b_pca_variance/loadings.csv | Table S8 |
| tables/tableS5c_correlations_raw_vs_diff.csv | Table S9 |
| tables/tableS4_rates_scenario.csv | Table S10 |
| tables/tableS7_denominator_decomposition.csv | Table S11 |
| tables/tableS8a/b (tipos de vegetação IBGE) | Table S12 / Fig. 4 |
| tables/tableS14*_stable_forest*.csv | Table S14 |
| tables/tableS15_mmu_from_lsmetrics.csv (scripts/py/figS6_fragments.py; substitui tableS15_small_patch_mmu.csv, cujo filtro G4 não testava o MMU) | Table S15 |
| tables/tableS6c_isolation_all_params.csv | Table S16 |
| tables/tableS18_protected_forest_2024.csv | Table S18 |
| tables/tableS19*_fire_annual*.csv | Table S19 |
| tables/tableS6a/b (rank por limiar) | Fig. S4 / Fig. S7 |
| tables/tableS13_fragments_size_class.csv (+ S13b resumo, S13c tendências); figures/figS6_fragments.png | Table S13 / Fig. S6 |
| figures/fig1_exposure_stacked.png | Fig. 1 (layout revisado: títulos por driver, Brasil primeiro, eixo Y 0–100 borda / 0–40 demais; paleta por driver; classes exclusivas; + _300dpi) |
| figures/fig3_pca_v7.png (`scripts/py/fig3_pca_v7.py`, 178 × 108 mm) | Fig. 3 (a: biplot, PC2 orientado com fogo = +0,98; b/c: mudança desde 1986 em DP). Substitui figures/fig3_pca.png |
| figures/figS_pca_biomes.png + tables/tableS_pca_biomes_loadings.csv (`scripts/py/figS_pca_biomes.py`) | Fig. S5 (PCA centrada por bioma + PCA de cada bioma), numeração de 13/12/2026 (RN05) |
| figures/fig2_maps_v5.png (`scripts/py/fig2_maps_v5.py`; mesmo layout da v2 com mapas/insets redimensionados) | Fig. 2 final, 190 × 174 mm (com floresta 2 km de fundo: gee/col11/fig2_maps) |
| figures/box1_fragmentation_v2.png (`scripts/py/box1_fragmentation_v2.py`; a, b densidade 1986/2024, c mudança; dados `data/raw/col11/fragments/fragments_forest_grid10km.csv` de lsmetrics/COL11_FOR_PAPER 04–05) | Box 1 / Fig. 1 (fragmentação 1986–2024; 150 × 158 mm, cabe no Box a 100%). O antigo Box 1 (ranking de tipos florestais, Fig. 5) passa a Box 2 |
| figures/fig4_forest_type_exposure.png | Fig. 4 (arte original, 0–100, escala própria por driver) |
| figures/figS2_forest_1986_2024.png | Fig. S2 |
| figures/figS4_edge_age.png | Fig. S3 |
| figures/figS3_rank_sensitivity.png | Fig. S4 |
| figures/figS2_correlations_raw_vs_diff.png | Fig. S5 |
| figures/figS1_flowchart.png | Fig. S1 (fluxograma, `scripts/py/figS1_flowchart.py`, 300 dpi) |

Fig. 1: `python3 scripts/py/fig1_exposure_stacked.py .`; Figs. 3 e 4: `python3 scripts/py/figs_original_style.py .`. Paletas por driver em `scripts/py/palettes.py` (borda vermelhos, patches cinzas, isolamento roxos, fogo original).
Fig. 2 (mapas): rasters de `gee/col11/fig2_maps/fig2_maps.py`; montagem pendente da exportação.
