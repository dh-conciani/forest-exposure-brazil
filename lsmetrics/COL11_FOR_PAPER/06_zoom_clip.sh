#!/usr/bin/env bash
# Step 6 - clip the 30 m fragment IDs and native-class rasters of 1986 and 2024 to the zoom window of the
# Box 1 figure (the 0.45 x 0.45 deg window with the largest gain in fragments containing forest, central
# Maranhao). Output: results/zoom/{fragment_raw_id,native}_<year>_zoom.tif (LZW, a few MB each).
# Override the window with ZOOM="W N E S".  Nothing outside this folder is written.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/config.sh"
read -r W N E S <<< "${ZOOM:--44.958 -4.392 -44.508 -4.842}"
out="$FP_RESULTS/zoom"; mkdir -p "$out"
for y in $YEARS; do
  gdal_translate -q -projwin "$W" "$N" "$E" "$S" -projwin_srs EPSG:4326 -co COMPRESS=LZW \
    "$(id_tif "$y")" "$out/fragment_raw_id_${y}_zoom.tif"
  gdal_translate -q -projwin "$W" "$N" "$E" "$S" -projwin_srs EPSG:4326 -co COMPRESS=LZW \
    "$(native_tif "$y")" "$out/native_${y}_zoom.tif"
  echo "[$y] ok"
done
tar -czf "$FP_RESULTS/zoom_box1.tar.gz" -C "$FP_RESULTS" zoom
ls -lh "$out" "$FP_RESULTS/zoom_box1.tar.gz"
