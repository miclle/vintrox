#!/bin/bash
# Full original pixels, same pose and non-support object population as the formal audit.
set -euo pipefail
cd "$(dirname "$0")/.."
model=${1:?Usage: review_drone_nozzles.sh saved.FCStd new-output-dir [meshes.json]}
out=${2:?Missing output directory}
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
bl=${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}
py="$fc/bin/python"
export PYTHONDONTWRITEBYTECODE=1
mkdir "$out"
meshes=${3:-"$out/meshes.json"}
if [[ -z ${3:-} ]]; then
    PYTHONPATH="$fc/lib" "$py" tools/export_candidate_drone_meshes.py --model "$model" --output "$meshes"
fi
"$py" tools/compare_drone_nozzles.py cameras "$out/cameras.json"
common=(--background --factory-startup --python-exit-code 1)
inputs=(--model "$model" --meshes "$meshes")
"$bl" "${common[@]}" --python tools/render_drone_concept.py -- "${inputs[@]}" \
    --device "${DRONE_DEVICE:-METAL}" --studio --comparison "$out/cameras.json" --output "$out/img"
"$bl" "${common[@]}" --python tools/render_drone_object_ids.py -- "${inputs[@]}" \
    --cameras "$out/cameras.json" --output "$out/ids"
"$py" tools/compare_drone_nozzles.py compare "$out" "$model" "$meshes" "$out/boards"
