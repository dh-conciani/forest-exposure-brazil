#!/usr/bin/env bash
# COL11_FOR_PAPER - configuration shared by all steps.
# Everything in ../COL11 is READ ONLY: this folder only reads its TIFFs/CSVs
# and writes into its own grassdata/, results/ and logs/.
# Any variable can be overridden on the command line, e.g.
#   YEARS="1986 2024" JOBS=2 bash 01_forest_crosstab.sh

FP_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd -P)"
export FP_ROOT
export COL11_ROOT="${COL11_ROOT:-$(cd -- "$FP_ROOT/../COL11" && pwd -P)}"

# Inputs produced by the COL11 pipeline
export ID_DIR="${ID_DIR:-$COL11_ROOT/results/id}"                       # <year>/fragment_raw_id_<year>.tif (03a)
export NATIVE_TIF_DIR="${NATIVE_TIF_DIR:-$COL11_ROOT/tif}"              # categorical native mask (02b)
export NATIVE_TIF_PATTERN="${NATIVE_TIF_PATTERN:-nativeMask-classification_%s.tif}"
export STATIC_DIR="${STATIC_DIR:-$COL11_ROOT/results/territory/static}" # territory_combo.tif + lookup (03e)

# Forest classes of the paper (Forest Formation, Mangrove, Flooded Forest, Wooded Restinga)
export FOREST_CLASSES="${FOREST_CLASSES:-3,5,6,49}"

# Years and parallel workers. Start with the two years used in the paper;
# the full series (1986..2024) is only needed for the time-series panel.
export YEARS="${YEARS:-1986 2024}"
export JOBS="${JOBS:-2}"

# Outputs (all inside this folder)
export FP_GRASSDB="$FP_ROOT/grassdata"
export FP_LOCATION="COL11FP"
export FP_RESULTS="$FP_ROOT/results"
export FP_LOGS="$FP_ROOT/logs"
mkdir -p "$FP_GRASSDB" "$FP_RESULTS/raw" "$FP_LOGS"

id_tif()     { printf '%s/%s/fragment_raw_id_%s.tif' "$ID_DIR" "$1" "$1"; }
native_tif() { printf "%s/$NATIVE_TIF_PATTERN" "$NATIVE_TIF_DIR" "$1"; }
combo_tif()  { printf '%s/territory_combo.tif' "$STATIC_DIR"; }
