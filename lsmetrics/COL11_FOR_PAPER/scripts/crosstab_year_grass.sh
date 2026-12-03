#!/usr/bin/env bash
# Runs INSIDE a GRASS session (called by 01_forest_crosstab.sh via grass --exec).
# Args: year id_tif native_tif combo_tif out_csv_gz
set -euo pipefail
y="$1"; id_tif="$2"; nat_tif="$3"; combo_tif="$4"; out="$5"
for f in "$id_tif" "$nat_tif" "$combo_tif"; do [[ -s "$f" ]] || { echo "Missing input: $f"; exit 1; }; done
g.gisenv
r.external --overwrite --quiet input="$id_tif"    output="id_$y"
r.external --overwrite --quiet input="$nat_tif"   output="nat_$y"
r.external --overwrite --quiet input="$combo_tif" output="combo"
g.region raster="id_$y" align="id_$y"

# identical grids are required (same check as 03e)
key() { r.info -g map="$1" | grep -E '^(north|south|east|west|nsres|ewres|rows|cols)=' | tr '\n' ' '; }
[[ "$(key "id_$y")" == "$(key "nat_$y")" ]]   || { echo "Grid mismatch id vs native mask"; key "id_$y"; key "nat_$y"; exit 1; }
[[ "$(key "id_$y")" == "$(key combo)" ]]      || { echo "Grid mismatch id vs territory combo"; key "id_$y"; key combo; exit 1; }

tmp="${out%.gz}.tmp"
echo "r.stats started $(date '+%F %T')"
# -a area (m2, ellipsoidal in lat/long), -c cell count, -N skip only all-NULL rows
r.stats -a -c -N --quiet input="id_$y,nat_$y,combo" separator=comma null_value=0 output="$tmp"
gzip -f "$tmp"
mv "$tmp.gz" "$out"
echo "rows: $(zcat "$out" | wc -l)"
echo "finished $(date '+%F %T')"
