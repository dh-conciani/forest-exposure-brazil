#!/usr/bin/env python3
"""Step 5 - fragments per 10 km cell (Box 2 hotspot map).

Reads results/raw/crosstab_grid_<year>.csv.gz (raw_id, class_id, combo_id, grid_id, area_m2, cells)
and writes results/fragments_forest_grid10km.csv
    year, grid_id, row, col, west, north, n_fragments, n_fragments_forest
Same fragment definition as Table S4 at country level (step 2, size_basis = inside_territory):
native fragment cut at the Brazil border, >= 0.5 ha inside Brazil; "forest" = >= 1 forest pixel.
Each fragment is split among the cells it covers in proportion to its area there, so the cells sum
exactly to the Brazil totals of fragments_forest_size_class.csv (checked below).
"""
import os, sys, glob
from pathlib import Path
import duckdb
res = Path(os.environ.get("FP_RESULTS", Path(__file__).resolve().parent / "results"))
static = Path(os.environ["STATIC_DIR"])
forest = ",".join(x for x in os.environ.get("FOREST_CLASSES", "3,5,6,49").replace(" ", ",").split(",") if x)
files = sorted(glob.glob(str(res / "raw" / "crosstab_grid_*.csv.gz")))
if not files:
    sys.exit("No results/raw/crosstab_grid_<year>.csv.gz - run 04_grid_crosstab.sh first")
W0, N0, D = -74.028 - 0.09 * 20, 5.418 + 0.09 * 20, 0.09
con = duckdb.connect()
con.execute(f"SET threads={int(os.environ.get('MB_DUCKDB_THREADS', '4'))}")
con.execute(f"SET memory_limit='{os.environ.get('MB_DUCKDB_MEMORY', '8GB')}'")
con.execute(f"CREATE TABLE lk AS SELECT combo_id, country_id FROM read_csv('{static/'territory_combo_lookup.csv'}', header=true)")
con.execute("CREATE TABLE out(year INTEGER, grid_id BIGINT, n_fragments DOUBLE, n_fragments_forest DOUBLE)")
for f in files:
    y = int(Path(f).name.split("_")[2].split(".")[0])
    print(f"[{y}] {f}", flush=True)
    con.execute(f"""CREATE OR REPLACE TABLE r AS
        SELECT r.raw_id, r.class_id, r.grid_id, r.area_m2 FROM read_csv('{f}', header=false,
          columns={{'raw_id':'BIGINT','class_id':'INTEGER','combo_id':'BIGINT','grid_id':'BIGINT','area_m2':'DOUBLE','cells':'BIGINT'}}) r
        JOIN lk USING (combo_id) WHERE r.raw_id > 0 AND lk.country_id <> 0""")
    con.execute(f"""CREATE OR REPLACE TABLE fr AS SELECT raw_id, sum(area_m2)/1e4 AS ha,
        coalesce(sum(area_m2) FILTER (WHERE class_id IN ({forest})), 0) > 0 AS has_forest
        FROM r GROUP BY raw_id HAVING sum(area_m2)/1e4 >= 0.5""")
    con.execute(f"""INSERT INTO out SELECT {y}, r.grid_id,
        sum(r.area_m2 / 1e4 / fr.ha), sum(r.area_m2 / 1e4 / fr.ha) FILTER (WHERE fr.has_forest)
        FROM r JOIN fr USING (raw_id) GROUP BY r.grid_id""")
    tot = con.execute(f"SELECT count(*), count(*) FILTER (WHERE has_forest) FROM fr").fetchone()
    cel = con.execute(f"SELECT sum(n_fragments), sum(n_fragments_forest) FROM out WHERE year = {y}").fetchone()
    print(f"  fragments >= 0.5 ha in Brazil: {tot[0]:,} (with forest {tot[1]:,}); sum of cells: {cel[0]:,.0f} ({cel[1]:,.0f})")
con.execute(f"""COPY (SELECT year, grid_id, grid_id // 10000 AS row, grid_id % 10000 AS col,
    round({W0} + (grid_id % 10000) * {D}, 3) AS west, round({N0} - (grid_id // 10000) * {D}, 3) AS north,
    round(n_fragments, 8) AS n_fragments, round(coalesce(n_fragments_forest, 0), 8) AS n_fragments_forest
    FROM out ORDER BY year, grid_id) TO '{res/'fragments_forest_grid10km.csv'}' (HEADER)""")
print("written:", res / "fragments_forest_grid10km.csv")
