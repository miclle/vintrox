#!/bin/bash
# Reuse the formal exterior cameras and measurements on the fully assembled study.
set -euo pipefail
cd "$(dirname "$0")/.."
model=cad/vintrox-layout.FCStd
work=${1:?Usage: review_layout.sh new-output-directory}
pkg=cad/comparison
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
bl=${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}
py="$fc/bin/python"
export PYTHONDONTWRITEBYTECODE=1
python3 -B tools/verify_layout.py --geometry-only
mkdir "$work"
work=$(cd "$work" && pwd)
PYTHONPATH="$fc/lib" "$py" tools/export_layout_review.py "$work"
for group in video dense stills sheet; do
    cameras="$pkg/$group-comparison/cameras.json"
    if [[ "$group" == dense ]]; then cameras="$pkg/dense-video-audit/cameras.json"; fi
    "$bl" --background --factory-startup --python-exit-code 1 \
        --python tools/render_drone_concept.py -- --model "$model" \
        --meshes "$work/meshes.json" --device CPU --comparison "$cameras" \
        --output "$work/$group-renders"
    "$py" tools/compare_drone_reference.py --renders "$work/$group-renders" \
        --cameras "$cameras" --output "$work/$group-comparison"
done
"$py" tools/compare_drone_nozzles.py cameras "$work/nozzle-cameras.json"
for group in video stills lip nozzle; do
    cameras="$pkg/$group-comparison/cameras.json"
    if [[ "$group" == lip ]]; then cameras="$pkg/side-lip/cameras.json"; fi
    if [[ "$group" == nozzle ]]; then cameras="$work/nozzle-cameras.json"; fi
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
"$py" tools/collect_layout_review.py "$work" "$work/review"
