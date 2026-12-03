#!/usr/bin/env bash
# Step 0 - check that every input exists and that the three rasters share one grid.
# Read only. Takes seconds. Paste the output back in the thread.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/config.sh"

echo "COL11_ROOT : $COL11_ROOT"
echo "YEARS      : $YEARS"
echo "FOREST     : $FOREST_CLASSES"
for cmd in grass gdalinfo python3 gzip parallel; do
  printf '%-9s: %s\n' "$cmd" "$(command -v "$cmd" || echo MISSING)"
done
grass --version 2>/dev/null | head -1 || true
python3 -c 'import duckdb; print("duckdb   :", duckdb.__version__)' || echo "duckdb   : MISSING (python3 -m pip install 'duckdb>=1.2,<2')"

grid() {  # size, pixel size and origin of a raster
  gdalinfo "$1" 2>/dev/null | grep -E '^Size is|^Pixel Size|^Origin' | tr '\n' ' '
}
# same size, origin and pixel within 1e-7 degree (~1 cm; pixel = 2.7e-4)
same_grid() {
  python3 - "$1" "$2" <<'PY'
import re, sys
a, b = (list(map(float, re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", s))) for s in sys.argv[1:3])
sys.exit(0 if len(a) == len(b) and a[:2] == b[:2] and all(abs(x - y) < 1e-7 for x, y in zip(a, b)) else 1)
PY
}
echo
ok=1
c="$(combo_tif)"
[[ -s "$c" ]] && echo "OK  combo  : $c" || { echo "MISSING combo: $c"; ok=0; }
[[ -s "$STATIC_DIR/territory_combo_lookup.csv" ]] && { echo "OK  lookup : $(head -1 "$STATIC_DIR/territory_combo_lookup.csv")"; } || { echo "MISSING lookup"; ok=0; }
ref=""; [[ -s "$c" ]] && ref="$(grid "$c")"
for y in $YEARS; do
  for f in "$(id_tif "$y")" "$(native_tif "$y")"; do
    if [[ -s "$f" ]]; then
      g="$(grid "$f")"
      if same_grid "$g" "$ref"; then echo "OK  $y : $f"; else echo "GRID DIFFERS $y : $f"; echo "    $g"; echo "    combo: $ref"; ok=0; fi
    else
      echo "MISSING $y : $f"; ok=0
      # help locate the native mask if the name differs
      [[ "$f" == *native* ]] && ls -1 "$NATIVE_TIF_DIR" 2>/dev/null | grep -- "$y" | head -5 | sed 's/^/    found: /'
    fi
  done
done
echo
f="$(native_tif "$(echo $YEARS | awk '{print $NF}')")"
[[ -s "$f" ]] && { echo "Native mask band info:"; gdalinfo "$f" | grep -E 'Type=|NoData' | head -3; }
(( ok )) && echo "ALL INPUTS OK" || { echo "SOME INPUTS MISSING OR MISALIGNED (see above)"; exit 1; }
