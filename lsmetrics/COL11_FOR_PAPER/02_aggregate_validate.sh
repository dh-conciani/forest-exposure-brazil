#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/config.sh"
python3 "$FP_ROOT/02_aggregate.py"
python3 "$FP_ROOT/03_validate.py" | tee "$FP_LOGS/validate.txt"
