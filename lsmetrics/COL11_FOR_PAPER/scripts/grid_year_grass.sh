#!/usr/bin/env bash
# Runs INSIDE a GRASS session (called by 04_grid_crosstab.sh via grass --exec).
# Args: year id_tif native_tif combo_tif out_csv_gz
# Cross-tabulates fragment ID x native class x territory combo x 10 km grid cell.
set -euo pipefail
y="$1"; id_tif="$2"; nat_tif="$3"; combo_tif="$4"; out="$5"
for f in "$id_tif" "$nat_tif" "$combo_tif"; do [[ -s "$f" ]] || { echo "Missing input: $f"; exit 1; }; done
r.external --overwrite --quiet input="$id_tif"    output="id_$y"
r.external --overwrite --quiet input="$nat_tif"   output="nat_$y"
r.external --overwrite --quiet input="$combo_tif" output="combo"
g.region raster="id_$y" align="id_$y"
# 0.09 degree grid (~10 km) aligned with the 0.018 degree grid of Fig. 2 (origin -74.028, 5.418),
# extended 20 cells west/north so every pixel gets a positive id: gid = row * 10000 + col
W0=$(python3 -c "print(-74.028 - 0.09 * 20)"); N0=$(python3 -c "print(5.418 + 0.09 * 20)")
r.mapcalc --overwrite --quiet "grid10 = int(($N0 - y()) / 0.09) * 10000 + int((x() - ($W0)) / 0.09)"
tmp="${out%.gz}.tmp"
echo "r.stats started $(date '+%F %T')"
r.stats -a -c -N --quiet input="id_$y,nat_$y,combo,grid10" separator=comma null_value=0 output="$tmp"
gzip -f "$tmp"; mv "$tmp.gz" "$out"
echo "rows: $(zcat "$out" | wc -l)"
echo "finished $(date '+%F %T')"
