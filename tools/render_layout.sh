#!/bin/bash
# Produce all six boards in a new scratch directory using the checked layout.
set -euo pipefail
cd "$(dirname "$0")/.."
work=${1:?Usage: render_layout.sh new-output-directory}
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
blender=${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}
export PYTHONDONTWRITEBYTECODE=1
python3 -B tools/verify_layout.py --geometry-only
PYTHONPATH="$fc/lib" "$fc/bin/python" -B tools/export_layout_views.py "$work"
work=$(cd "$work" && pwd)
"$blender" --background --factory-startup --python-exit-code 1 --python tools/render_layout.py \
    -- "$work" --device "${LAYOUT_DEVICE:-METAL}" --size 2100 --samples 64
"$fc/bin/python" -B tools/draw_layout.py "$work"
python3 -B tools/verify_layout.py --previews "$work/sheets"
