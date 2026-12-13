#!/usr/bin/env python3
"""Step 4 - how much of each fragment is forest (forest-only vs mixed fragments).

Reads the same raw crosstabs as 02_aggregate.py (results/raw/crosstab_<year>.csv.gz:
raw_id, class_id, combo_id, area_m2, cells) and writes

  results/fragments_forest_purity.csv
      year, level (country|biome), territory_id, size_order, size_class, purity_order,
      purity_class, n_fragments, native_area_ha, forest_area_ha

Unit and size basis are the ones of the main table: native-vegetation fragments (all
native classes dissolved, 8-neighbour), cut at the territory border
(inside_territory). Only fragments with at least one forest pixel are counted.
purity_class = forest share of the fragment's native area inside the territory:
  1 forest_only   100% forest classes (no other native class inside the fragment)
  2 forest_75_100 75% to <100%
  3 forest_50_75  50% to <75%
  4 forest_25_50  25% to <50%
  5 forest_lt25   >0% to <25%
Usage: python3 04_forest_purity.py   (env from config.sh)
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
PUR = ["forest_only", "forest_75_100", "forest_50_75", "forest_25_50", "forest_lt25"]
size_case = "CASE " + " ".join(f"WHEN inside_ha < {b} THEN {i+1}" for i, b in enumerate(BOUNDS)) + f" ELSE {len(BOUNDS)+1} END"
# forest_only uses an exact comparison of the summed areas (same pixels, same pixel areas)
pur_case = """CASE WHEN inside_forest_ha >= inside_ha - 1e-9 THEN 1
                   WHEN inside_forest_ha >= 0.75 * inside_ha THEN 2
                   WHEN inside_forest_ha >= 0.50 * inside_ha THEN 3
                   WHEN inside_forest_ha >= 0.25 * inside_ha THEN 4
                   ELSE 5 END"""

con = duckdb.connect()
con.execute(f"SET threads={int(os.environ.get('MB_DUCKDB_THREADS', '4'))}")
con.execute(f"SET memory_limit='{os.environ.get('MB_DUCKDB_MEMORY', '8GB')}'")
con.execute(f"CREATE TABLE sc AS SELECT * FROM (VALUES {','.join(f'({i+1},{chr(39)}{l}{chr(39)})' for i,l in enumerate(LABELS))}) t(size_order,size_class)")
con.execute(f"CREATE TABLE pc AS SELECT * FROM (VALUES {','.join(f'({i+1},{chr(39)}{l}{chr(39)})' for i,l in enumerate(PUR))}) t(purity_order,purity_class)")
con.execute(f"CREATE TABLE lk AS SELECT * FROM read_csv('{static/'territory_combo_lookup.csv'}', header=true)")
fl = ",".join(map(str, forest))

con.execute("""CREATE TABLE out(year INTEGER, level VARCHAR, territory_id BIGINT, size_order INTEGER,
    size_class VARCHAR, purity_order INTEGER, purity_class VARCHAR, n_fragments BIGINT,
    native_area_ha DOUBLE, forest_area_ha DOUBLE)""")
for f in files:
    y = int(Path(f).name.split("_")[1].split(".")[0])
    print(f"[{y}] {f}", flush=True)
    con.execute(f"""CREATE OR REPLACE TABLE r AS SELECT * FROM read_csv('{f}', header=false,
        columns={{'raw_id':'BIGINT','class_id':'INTEGER','combo_id':'BIGINT','area_m2':'DOUBLE','cells':'BIGINT'}})
        WHERE raw_id > 0""")
    con.execute(f"""CREATE OR REPLACE TABLE fi AS
        WITH t AS (
            SELECT 'country' AS level, l.country_id AS territory_id, r.raw_id, r.class_id, r.area_m2
              FROM r JOIN lk l USING (combo_id) WHERE l.country_id <> 0
            UNION ALL
            SELECT 'biome', l.refined_biome_id, r.raw_id, r.class_id, r.area_m2
              FROM r JOIN lk l USING (combo_id) WHERE l.refined_biome_id <> 0)
        SELECT level, territory_id, raw_id, sum(area_m2)/1e4 AS inside_ha,
               coalesce(sum(area_m2) FILTER (WHERE class_id IN ({fl})), 0)/1e4 AS inside_forest_ha
        FROM t GROUP BY ALL""")
    con.execute(f"""INSERT INTO out
        SELECT {y}, level, territory_id, so, sc.size_class, po, pc.purity_class,
               count(*), sum(inside_ha), sum(inside_forest_ha)
        FROM (SELECT *, {size_case} AS so, {pur_case} AS po FROM fi WHERE inside_forest_ha > 0) x
        JOIN sc ON sc.size_order = x.so JOIN pc ON pc.purity_order = x.po
        GROUP BY ALL""")
    for row in con.execute(f"""SELECT level, territory_id, sum(n_fragments) AS n,
            sum(n_fragments) FILTER (WHERE purity_order = 1) AS n_forest_only,
            round(100 * sum(forest_area_ha) FILTER (WHERE purity_order = 1) / sum(forest_area_ha), 1) AS pct_forest_in_forest_only
            FROM out WHERE year = {y} GROUP BY ALL ORDER BY 1, 2""").fetchall():
        print("  ", row, flush=True)

out = res / "fragments_forest_purity.csv"
con.execute(f"COPY (SELECT * FROM out ORDER BY year, level, territory_id, size_order, purity_order) TO '{out}' (HEADER)")
print("written:", out)
