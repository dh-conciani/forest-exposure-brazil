#!/usr/bin/env bash
# Step 4 - per year, cross-tabulate (fragment ID x native class x territory combo x 10 km grid cell),
# for the fragmentation hotspot map (Box 2). Output: results/raw/crosstab_grid_<year>.csv.gz
#   raw_id, class_id, combo_id, grid_id, area_m2, cells     (0 = NULL)
# Uses the same GRASS location as step 1; nothing outside this folder is written.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/config.sh"
exec 9>"$FP_LOGS/04_grid_crosstab.lock"
if ! flock -n 9; then echo "Another 04_grid_crosstab.sh is already running."; exit 1; fi
export LOC="$FP_GRASSDB/$FP_LOCATION"
first_year="$(echo $YEARS | awk '{print $1}')"
[[ -d "$LOC/PERMANENT" ]] || grass -e -c "$(id_tif "$first_year")" "$LOC"
run_year() {
  local y="$1" out="$FP_RESULTS/raw/crosstab_grid_${1}.csv.gz" log="$FP_LOGS/crosstab_grid_${1}.log"
  if [[ -s "$out" ]]; then echo "[$y] exists, skipping ($out)"; return 0; fi
  local ms="$LOC/g$y"; rm -f "$ms/.gislock"
  local flag=(); [[ -d "$ms" ]] || flag=(-c)
  echo "[$y] started $(date '+%F %T') - log: $log"
  grass "${flag[@]}" "$ms" --exec bash "$FP_ROOT/scripts/grid_year_grass.sh" \
    "$y" "$(id_tif "$y")" "$(native_tif "$y")" "$(combo_tif)" "$out" >"$log" 2>&1 \
    && echo "[$y] done $(date '+%F %T')" \
    || { echo "[$y] FAILED - tail of $log:"; tail -20 "$log"; return 1; }
}
export -f run_year id_tif native_tif combo_tif
if command -v parallel >/dev/null 2>&1 && (( JOBS > 1 )); then
  parallel --line-buffer -j "$JOBS" run_year ::: $YEARS
else
  for y in $YEARS; do run_year "$y"; done
fi
python3 "$FP_ROOT/05_grid_density.py"
