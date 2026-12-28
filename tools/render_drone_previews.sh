#!/bin/bash
# Material presentation from the exact same mesh as the fixed-camera audit.
set -euo pipefail
cd "$(dirname "$0")/.."
model=${1:?Usage: render_drone_previews.sh model.FCStd review-dir new-output-dir}
review=${2:?Missing review directory}
output=${3:?Missing output directory}
bl=${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
device=${DRONE_DEVICE:-METAL}
cameras=cad/comparison/video-comparison/cameras.json
export PYTHONDONTWRITEBYTECODE=1
mkdir "$output"
render_studio() {
    "$bl" --background --factory-startup --python-exit-code 1 \
        --python tools/render_drone_concept.py -- --model "$model" \
        --meshes "$review/meshes.json" --device "$device" --studio "$@"
}
render_studio --views hero --review-board --output "$output/renders"
render_studio --comparison "$cameras" --output "$output/studio-renders"
"$fc/bin/python" tools/compare_drone_reference.py --renders "$output/studio-renders" \
    --cameras "$cameras" --output "$output/studio-comparison"
