#!/usr/bin/env python3
"""Step 2 - fragment counts by size class with their forest content.

Reads results/raw/crosstab_<year>.csv.gz (raw_id, class_id, combo_id, area_m2, cells)
and the COL11 territory lookup, and writes

  results/fragments_forest_size_class.csv
      year, level (country|biome), territory_id, product, size_basis, size_class,
      size_order, n_fragments, total_area_ha, n_fragments_forest, forest_area_ha
  results/fragments_class_area_by_size.csv   (native area by LULC class, for checks)

Fragments are the NATIVE-VEGETATION fragments of 03a (all native classes dissolved,
8-neighbour) - the same unit used by the small-patch exposure driver.
  n_fragments          all native fragments (should reproduce the previous table)
  total_area_ha        native area of those fragments inside the territory
  n_fragments_forest   fragments with >= 1 forest pixel inside the territory
  forest_area_ha       forest area (FOREST_CLASSES) inside those fragments
size_basis
  whole_fragment       size class from the whole fragment's native area
  inside_territory     size class from the part inside the territory (fragment cut
                       at the biome border, as in the GEE exposure scripts)
Usage: python3 02_aggregate.py   (env from config.sh: FP_RESULTS, STATIC_DIR, FOREST_CLASSES, YEARS)
"""
import os, sys, glob
from pathlib import Path
import duckdb

res = Path(os.environ.get("FP_RESULTS", Path(__file__).resolve().parent / "results"))
static = Path(os.environ["STATIC_DIR"])
forest = [int(x) for x in os.environ.get("FOREST_CLASSES", "3,5,6,49").replace(" ", ",").split(",") if x]
files = sorted(glob.glob(str(res / "raw" / "crosstab_*.csv.gz")))
if not files:
    sys.exit("No results/raw/crosstab_<year>.csv.gz found - run 01_forest_crosstab.sh first")

BOUNDS = [0.5, 1, 5, 10, 50, 100, 500, 1000, 5000, 10000]
LABELS = ["<0.5 ha", "0.5–1 ha", "1–5 ha", "5–10 ha", "10–50 ha", "50–100 ha",
          "100–500 ha", "500–1000 ha", "1000–5000 ha", "5000–10000 ha", "10000+ ha"]
def case(col):
    w = " ".join(f"WHEN {col} < {b} THEN {i+1}" for i, b in enumerate(BOUNDS))
    return f"CASE {w} ELSE {len(BOUNDS)+1} END"

con = duckdb.connect()
con.execute(f"SET threads={int(os.environ.get('MB_DUCKDB_THREADS', '4'))}")
con.execute(f"SET memory_limit='{os.environ.get('MB_DUCKDB_MEMORY', '8GB')}'")
con.execute(f"CREATE TABLE sc AS SELECT * FROM (VALUES {','.join(f'({i+1},{chr(39)}{l}{chr(39)})' for i,l in enumerate(LABELS))}) t(size_order,size_class)")
con.execute(f"CREATE TABLE lk AS SELECT * FROM read_csv('{static/'territory_combo_lookup.csv'}', header=true)")
lk_cols = [r[0] for r in con.execute("DESCRIBE lk").fetchall()]
for c in ("combo_id", "country_id", "refined_biome_id"):
    if c not in lk_cols:
        sys.exit(f"territory_combo_lookup.csv lacks {c}: {lk_cols}")
fl = ",".join(map(str, forest))

con.execute("CREATE TABLE out_main(year INTEGER, level VARCHAR, territory_id BIGINT, product VARCHAR, size_basis VARCHAR, size_class VARCHAR, size_order INTEGER, n_fragments BIGINT, total_area_ha DOUBLE, n_fragments_forest BIGINT, forest_area_ha DOUBLE)")
con.execute("CREATE TABLE out_cls(year INTEGER, level VARCHAR, territory_id BIGINT, size_basis VARCHAR, size_order INTEGER, class_id INTEGER, area_ha DOUBLE)")
for f in files:
    y = int(Path(f).name.split("_")[1].split(".")[0])
    print(f"[{y}] {f}", flush=True)
    con.execute(f"""CREATE OR REPLACE TABLE r AS SELECT * FROM read_csv('{f}', header=false,
        columns={{'raw_id':'BIGINT','class_id':'INTEGER','combo_id':'BIGINT','area_m2':'DOUBLE','cells':'BIGINT'}})
        WHERE raw_id > 0""")
    nocls = con.execute("SELECT coalesce(sum(cells),0) FROM r WHERE class_id = 0").fetchone()[0]
    if nocls:
        print(f"  WARNING: {nocls} fragment cells have NULL class in the native mask", flush=True)
    # whole-fragment native and forest area
    con.execute(f"""CREATE OR REPLACE TABLE w AS SELECT raw_id, sum(area_m2)/1e4 AS whole_ha,
        sum(area_m2) FILTER (WHERE class_id IN ({fl}))/1e4 AS whole_forest_ha FROM r GROUP BY raw_id""")
    # part inside each territory (country, biome)
    con.execute(f"""CREATE OR REPLACE TABLE t AS
        SELECT 'country' AS level, l.country_id AS territory_id, r.raw_id, r.class_id, r.area_m2
          FROM r JOIN lk l USING (combo_id) WHERE l.country_id <> 0
        UNION ALL
        SELECT 'biome', l.refined_biome_id, r.raw_id, r.class_id, r.area_m2
          FROM r JOIN lk l USING (combo_id) WHERE l.refined_biome_id <> 0""")
    con.execute(f"""CREATE OR REPLACE TABLE fi AS SELECT level, territory_id, raw_id,
        sum(area_m2)/1e4 AS inside_ha,
        coalesce(sum(area_m2) FILTER (WHERE class_id IN ({fl})), 0)/1e4 AS inside_forest_ha
        FROM t GROUP BY ALL""")
    for basis, col in (("whole_fragment", "w.whole_ha"), ("inside_territory", "fi.inside_ha")):
        con.execute(f"""INSERT INTO out_main
            SELECT {y} AS year, fi.level, fi.territory_id, 'col11_forest_paper' AS product,
                   '{basis}' AS size_basis, sc.size_class, so AS size_order,
                   count(*) AS n_fragments, sum(fi.inside_ha) AS total_area_ha,
                   count(*) FILTER (WHERE fi.inside_forest_ha > 0) AS n_fragments_forest,
                   sum(fi.inside_forest_ha) AS forest_area_ha
            FROM (SELECT fi.*, {case(col)} AS so FROM fi JOIN w USING (raw_id)) fi
            JOIN sc ON sc.size_order = fi.so
            GROUP BY ALL""")
        con.execute(f"""INSERT INTO out_cls
            SELECT {y} AS year, t.level, t.territory_id, '{basis}' AS size_basis, so AS size_order,
                   t.class_id, sum(t.area_m2)/1e4 AS area_ha
            FROM t JOIN (SELECT fi.level, fi.territory_id, fi.raw_id, {case(col)} AS so
                         FROM fi JOIN w USING (raw_id)) k USING (level, territory_id, raw_id)
            GROUP BY ALL""")
    for row in con.execute(f"""SELECT level, territory_id, sum(n_fragments), sum(n_fragments_forest),
            round(sum(total_area_ha)), round(sum(forest_area_ha)) FROM out_main
            WHERE year={y} AND size_basis='whole_fragment' GROUP BY ALL ORDER BY 1,2""").fetchall():
        print("  ", row, flush=True)

con.execute(f"COPY (SELECT * FROM out_main ORDER BY year, level, territory_id, size_basis, size_order) TO '{res/'fragments_forest_size_class.csv'}' (HEADER)")
con.execute(f"COPY (SELECT * FROM out_cls ORDER BY year, level, territory_id, size_basis, size_order, class_id) TO '{res/'fragments_class_area_by_size.csv'}' (HEADER)")
print("written:", res / "fragments_forest_size_class.csv")
print("written:", res / "fragments_class_area_by_size.csv")
