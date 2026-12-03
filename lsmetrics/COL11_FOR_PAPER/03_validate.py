#!/usr/bin/env python3
"""Step 3 - does the new table reproduce the previous one (all native fragments)?

Compares n_fragments and total_area_ha of results/fragments_forest_size_class.csv
with reference/classes_area_anuais_pais_bioma.csv (products col11_old_track and
col11_v2_track) for every year/level/territory/size class present in both, for each
size_basis, and prints the largest relative differences. The best-matching
basis/product tells which definition the previous table used.
Also prints the forest share of fragments and of area by biome (sanity check).
"""
import os, sys
from pathlib import Path
import duckdb

root = Path(__file__).resolve().parent
res = Path(os.environ.get("FP_RESULTS", root / "results"))
new = res / "fragments_forest_size_class.csv"
ref = Path(os.environ.get("FP_REFERENCE", root / "reference" / "classes_area_anuais_pais_bioma.csv"))
for p in (new, ref):
    if not p.is_file(): sys.exit(f"missing {p}")
con = duckdb.connect()
con.execute(f"CREATE TABLE n AS SELECT * FROM read_csv('{new}', header=true)")
con.execute(f"CREATE TABLE r AS SELECT * FROM read_csv('{ref}', header=true)")
print("Territory ids  new:", con.execute("SELECT level, list(DISTINCT territory_id ORDER BY territory_id) FROM n GROUP BY 1 ORDER BY 1").fetchall())
print("Territory ids  ref:", con.execute("SELECT level, list(DISTINCT territory_id ORDER BY territory_id) FROM r GROUP BY 1 ORDER BY 1").fetchall())
print("\nMax |relative difference| new vs reference, same year/level/territory/size class:")
for row in con.execute("""
  SELECT n.size_basis, r.product, count(*) AS cells,
         round(100*max(abs(n.n_fragments - r.n_fragments)/greatest(r.n_fragments,1)),2) AS max_pct_n,
         round(100*max(abs(n.total_area_ha - r.total_area_ha)/greatest(r.total_area_ha,1)),2) AS max_pct_area,
         round(100*(sum(n.n_fragments)/sum(r.n_fragments)-1),3) AS total_pct_n
  FROM n JOIN r ON n.year=r.year AND n.level=r.level AND n.territory_id=r.territory_id AND n.size_order=r.size_order
  GROUP BY ALL ORDER BY max_pct_n""").fetchall():
    print("  basis=%-16s product=%-16s cells=%4d  max%%diff n=%6s  area=%6s  total n diff%%=%s" % row)
print("\nForest content (whole_fragment basis): year, level, territory, %fragments with forest, %native area that is forest")
for row in con.execute("""
  SELECT year, level, territory_id, round(100*sum(n_fragments_forest)/sum(n_fragments),1),
         round(100*sum(forest_area_ha)/sum(total_area_ha),1)
  FROM n WHERE size_basis='whole_fragment' GROUP BY ALL ORDER BY 1,2,3""").fetchall():
    print("  ", row)
