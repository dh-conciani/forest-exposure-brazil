#!/usr/bin/env bash
# Step 1 - per year, cross-tabulate (raw fragment ID x native class x territory combo)
# with GRASS r.stats, exactly like 03e_territory_transition.R does for IDs x combo.
# Output: results/raw/crosstab_<year>.csv.gz with columns
#   raw_id, class_id, combo_id, area_m2, cells      (0 = NULL)
# One GRASS mapset per year in ./grassdata (the COL11 GRASS database is not touched;
# rasters are linked with r.external, nothing is copied).
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/config.sh"

# only one launch at a time: a second launch exits instead of competing for RAM
exec 9>"$FP_LOGS/01_forest_crosstab.lock"
if ! flock -n 9; then echo "Another 01_forest_crosstab.sh is already running - not starting a second one."; exit 1; fi

export LOC="$FP_GRASSDB/$FP_LOCATION"
first_year="$(echo $YEARS | awk '{print $1}')"
if [[ ! -d "$LOC/PERMANENT" ]]; then
  echo "Creating GRASS location from $(id_tif "$first_year")"
  grass -e -c "$(id_tif "$first_year")" "$LOC"
fi

run_year() {
  local y="$1"
  local out="$FP_RESULTS/raw/crosstab_${y}.csv.gz"
  local log="$FP_LOGS/crosstab_${y}.log"
  if [[ -s "$out" ]]; then echo "[$y] exists, skipping ($out)"; return 0; fi
  local ms="$LOC/y$y"
  # a year already running in another launch is skipped; a lock left by a killed run is removed
  if pgrep -f "COL11FP/y$y( |$)" >/dev/null 2>&1; then echo "[$y] already running elsewhere, skipping"; return 0; fi
  rm -f "$ms/.gislock"
  local flag=(); [[ -d "$ms" ]] || flag=(-c)
  echo "[$y] started $(date '+%F %T') - log: $log"
  grass "${flag[@]}" "$ms" --exec bash "$FP_ROOT/scripts/crosstab_year_grass.sh" \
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
ls -lh "$FP_RESULTS/raw/"
