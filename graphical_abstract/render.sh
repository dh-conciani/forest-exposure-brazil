#!/usr/bin/env bash
# Render the graphical abstract (5:2, 3000 x 1200 px) from source/graphical_abstract.html
# with headless Chrome/Chromium. Usage (from the repository root): bash graphical_abstract/render.sh [outdir]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="${1:-$here}"
chrome="$(command -v google-chrome || command -v chromium || command -v chromium-browser)"
"$chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=3 \
  --window-size=1000,400 --screenshot="$out/Graphical_Abstract.png" "file://$here/source/graphical_abstract.html"
echo "wrote $out/Graphical_Abstract.png (TIFF and PDF: python3 graphical_abstract/to_tif_pdf.py $out)"
