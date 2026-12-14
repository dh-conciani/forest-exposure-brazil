# COL11_FOR_PAPER: fragmentos nativos com floresta

Esta pasta gera a tabela de apoio do artigo: o número de fragmentos de vegetação
nativa por classe de tamanho, quantos deles contêm floresta (classes 3, 5, 6 e 49) e
a área florestal dentro deles, por bioma e Brasil.

**A pasta `../COL11` é usada só para leitura.** Daqui só se leem os TIFFs e CSVs já
produzidos pelo pipeline (03a: `fragment_raw_id_<ano>.tif`; 02b: máscara nativa
categórica; 03e: `territory_combo.tif` e o lookup). Tudo o que é gerado fica dentro
desta pasta (`grassdata/`, `results/`, `logs/`). Nada é republicado no GCS ou no GEE.

## Como funciona

1. `00_check_inputs.sh`: confere se os arquivos existem e se os três rasters têm a mesma grade.
2. `01_forest_crosstab.sh`: para cada ano, roda `r.stats -a -c` sobre
   (ID do fragmento × classe nativa × território), como o 03e já faz com ID × território.
   Os rasters entram por `r.external`, sem cópia. Há um mapset por ano em `grassdata/COL11FP/`.
3. `02_aggregate.py`: com DuckDB, calcula o tamanho de cada fragmento e a área florestal
   dele, e agrega por classe de tamanho, bioma e Brasil.
4. `03_validate.py`: compara a contagem de **todos** os fragmentos com a tabela anterior
   (`reference/classes_area_anuais_pais_bioma.csv`) para mostrar qual definição ela usou.

## Comandos (servidor, via SSH)

No `/mnt/Files-Geo` os scripts são chamados com `bash`, por causa do noexec.

```bash
cd /mnt/Files-Geo/Arquivos/DEGRADACAO/LSMETRICS
# (a pasta COL11_FOR_PAPER já copiada para cá, ao lado da COL11)
cd COL11_FOR_PAPER

# 0) conferir as entradas (segundos). Cole a saída na thread.
bash 00_check_inputs.sh

# 1) cruzamento por ano. Comece por 1986 e 2024.
YEARS="1986 2024" JOBS=2 bash 01_forest_crosstab.sh
#    para a série completa depois (opcional, usada no painel temporal):
#    YEARS="$(seq -s ' ' 1986 2024)" JOBS=4 bash 01_forest_crosstab.sh

# 2+3) agregação e validação contra a tabela anterior. Cole a saída na thread.
bash 02_aggregate_validate.sh
```

Se a máscara nativa tiver outro nome em `../COL11/tif`, o passo 0 lista os arquivos
do ano. Nesse caso, ajuste o padrão, por exemplo
`NATIVE_TIF_PATTERN='nativeMask_%s.tif' bash 00_check_inputs.sh` (e use o mesmo
`NATIVE_TIF_PATTERN=...` no passo 1).

Para rodar desconectado do SSH:
`nohup env YEARS="1986 2024" JOBS=2 bash 01_forest_crosstab.sh > logs/run.log 2>&1 &`
e acompanhe com `tail -f logs/run.log`.

## Mapa de hotspots (Box 2)

As tabelas do passo 1 não têm localização, então é preciso mais um cruzamento com uma grade de ~10 km
(0,09°, alinhada à grade de 2 km da Fig. 2):

```bash
YEARS="1986 2024" JOBS=2 bash 04_grid_crosstab.sh    # roda 04 (GRASS) e 05 (DuckDB)
```

- `04_grid_crosstab.sh` gera `results/raw/crosstab_grid_<ano>.csv.gz` (ID × classe × território × célula).
- `05_grid_density.py` gera `results/fragments_forest_grid10km.csv`: fragmentos ≥0,5 ha dentro do Brasil por
  célula, todos e só os com floresta. Cada fragmento é repartido entre as células pela área, então a soma das
  células bate com o total Brasil da Tabela S4 (o script imprime a conferência).

## Saídas

- `results/fragments_forest_size_class.csv`: entra no repositório do artigo em
  `data/raw/col11/fragments/`. Colunas: `year, level, territory_id, product,
  size_basis, size_class, size_order, n_fragments, total_area_ha, n_fragments_forest,
  forest_area_ha`.
  - `size_basis = whole_fragment`: a classe de tamanho vem da área do fragmento inteiro.
  - `size_basis = inside_territory`: a classe de tamanho vem da parte dentro do bioma,
    com o fragmento cortado no limite, como nos scripts GEE dos vetores.
- `results/fragments_class_area_by_size.csv`: área por classe LULC em cada classe de
  tamanho, para conferência.
- `results/raw/crosstab_<ano>.csv.gz`: tabela cruzada bruta, que permite refazer tudo sem GRASS.

## Requisitos

São os mesmos do COL11: `grass`, `gdalinfo`, `parallel` (opcional), `python3` com
`duckdb>=1.2`. Não é preciso R nem credenciais.

## Citação

O módulo de degradação usa e adapta, para o número e a área dos fragmentos, o
algoritmo de área de fragmento do LSMetrics (fragmentos como clumps 8-vizinhos de
habitat, com área somada). Ele foi paralelizado e otimizado para todo o Brasil a 30 m.
Cite:

> Niebuhr, B. B. S., Martello, F., Ribeiro, J. W., Vancine, M. H., Muylaert, R. L.,
> Campos, V. E. W., … Ribeiro, M. C. (2018). Landscape Metrics (LSMetrics): a spatially
> explicit tool for calculating connectivity and other ecologically-scaled landscape
> metrics. In preparation. https://github.com/LEEClab/LS_METRICS

## Step 4: forest-only vs mixed fragments

`python3 04_forest_purity.py` (after `source config.sh`) re-reads `results/raw/crosstab_<year>.csv.gz`.
It does not rerun GRASS. It writes `results/fragments_forest_purity.csv`, which classifies each
native fragment that contains forest by its forest share inside the territory: forest only (100%),
75–<100%, 50–<75%, 25–<50% or <25%. Counts and forest area are given by year, territory and
size class, on the same `inside_territory` basis as the main table.
