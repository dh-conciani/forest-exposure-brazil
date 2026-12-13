# Floresta sob proteção formal (R2 8.8, G6)

`run_protected_forest_colab.ipynb` roda `protected_forest.py`: uma task, um CSV por bioma, Col. 11, 2024.

- Protegido = UCs sem APA (CNUC 2026) ∪ TIs (FUNAI 2026), mesmas camadas da plataforma MapBiomas; sobreposição contada uma vez.
- Floresta = classes 3, 5, 6, 49. Vegetação nativa (3, 4, 5, 6, 49, 11, 12, 32, 29, 50) só como referência.
- Saída: `Drive/PAPER-DEGRAD-COL11/protected_forest_col11_2024.csv` (+ `_summary.csv` com Brasil e %).
- Copiar para `data/raw/col11/protected/`.

Estimativa prévia (áreas dos polígonos × fração florestal da plataforma): ≈ 48% da floresta do Brasil;
com vegetação nativa no denominador ≈ 37–39%.
