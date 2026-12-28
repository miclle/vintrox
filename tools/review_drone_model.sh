#!/bin/bash
# Reproduce the reference boards, coverage checks and component measurements.
# Supply a saved FCStd and a new/empty scratch directory outside the delivery.
set -euo pipefail
cd "$(dirname "$0")/.."
model=${1:?Usage: review_drone_model.sh model.FCStd empty-output-dir [order-from.FCStd]}
work=${2:?Missing empty output directory}
pkg=cad/comparison
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
bl=${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}
py="$fc/bin/python"
mkdir -p "$work"
if [[ -n "$(ls -A "$work")" ]]; then
    echo "The output directory must be empty" >&2
    exit 1
fi
export PYTHONDONTWRITEBYTECODE=1
args=(--model "$model" --output "$work/meshes.json")
if [[ -n "${3:-}" ]]; then args+=(--order-from "$3"); fi
PYTHONPATH="$fc/lib" "$py" tools/export_candidate_drone_meshes.py \
    "${args[@]}"
for group in video stills sheet dense; do
    cameras="$pkg/$group-comparison/cameras.json"
    if [[ "$group" == dense ]]; then cameras="$pkg/dense-video-audit/cameras.json"; fi
    "$bl" --background --factory-startup --python-exit-code 1 \
        --python tools/render_drone_concept.py -- --model "$model" \
        --meshes "$work/meshes.json" --device CPU --comparison "$cameras" \
        --output "$work/$group-renders"
    "$py" tools/compare_drone_reference.py --renders "$work/$group-renders" \
        --cameras "$cameras" --output "$work/$group-comparison"
done
for group in video stills lip; do
    cameras="$pkg/$group-comparison/cameras.json"
    if [[ "$group" == lip ]]; then cameras="$pkg/side-lip/cameras.json"; fi
    "$bl" --background --factory-startup --python-exit-code 1 \
        --python tools/render_drone_object_ids.py -- --model "$model" \
        --meshes "$work/meshes.json" --cameras "$cameras" --output "$work/$group-ids"
done
"$py" tools/recompute_drone_component_contours.py --package "$pkg" --model "$model" \
    --annotations "$pkg/landmarks/components.json" --work-dir "$work" \
    --output "$work/current-component-contours.json"
"$py" tools/measure_drone_visible_lip.py "$pkg/side-lip/cameras.json" "$work/lip-ids" \
    "$work/meshes.json" "$pkg/side-ring-fit.json" "$work/visible-lip.json"
"$py" tools/measure_drone_details.py --package "$pkg" --model "$model" --work-dir "$work"
"$py" tools/audit_drone_silhouettes.py --package "$pkg" --model "$model" --work-dir "$work"
