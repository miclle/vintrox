#!/bin/bash
# Run isolated FreeCAD processes. The user's open documents remain untouched.
set -euo pipefail
cd "$(dirname "$0")/.."
source_model=${1:?Usage: build_drone_candidate.sh baseline.FCStd parameters.json new-directory}
recipe=${2:?Missing recipe}
work=${3:?Missing new candidate directory}
freecad=${FREECAD_BIN:-/Applications/FreeCAD.app/Contents/MacOS/FreeCAD}
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
mkdir "$work"
work=$(cd "$work" && pwd)
source_model=$(cd "$(dirname "$source_model")" && pwd)/$(basename "$source_model")
recipe=$(cd "$(dirname "$recipe")" && pwd)/$(basename "$recipe")
run_freecad_macro() {
    local macro=$1
    shift
    env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" QT_QPA_PLATFORM=cocoa \
        "$@" "$freecad" --safe-mode --user-cfg "$work/$macro-user.cfg" \
        --system-cfg "$work/$macro-system.cfg" "$PWD/tools/$macro.FCMacro"
}
run_freecad_macro refine_drone VINTROX_SOURCE="$source_model" VINTROX_RECIPE="$recipe" \
    VINTROX_OUTPUT="$work/model"
model="$work/model/candidate.FCStd"
test -s "$work/model/build.json"
run_freecad_macro export_drone_colored_step VINTROX_FCSTD="$model" VINTROX_STEP_DIR="$work/export"
test -s "$work/export/step-colors.json"
PYTHONPATH="$fc/lib" "$fc/bin/python" tools/check_drone_solids.py "$source_model" "$model" \
    "$work/export/candidate.step" "$work/model/build.json" "$work/readback-verification.json"
