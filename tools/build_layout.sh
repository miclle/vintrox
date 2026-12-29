#!/bin/bash
# Launch isolated GUI processes, never bind to an interactive FreeCAD session.
set -euo pipefail
cd "$(dirname "$0")/.."
work=${1:?Usage: build_layout.sh new-output-directory [inputs-directory]}
inputs=$(cd "${2:-cad/layout}" && pwd)
freecad=${FREECAD_BIN:-/Applications/FreeCAD.app/Contents/MacOS/FreeCAD}
fc=${FREECAD_RESOURCES:-/Applications/FreeCAD.app/Contents/Resources}
mkdir "$work"
work=$(cd "$work" && pwd)
for action in build audit; do
    env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" QT_QPA_PLATFORM=cocoa \
        PYTHONDONTWRITEBYTECODE=1 VINTROX_LAYOUT_WORK="$work" VINTROX_LAYOUT_ACTION="$action" \
        VINTROX_LAYOUT_INPUTS="$inputs" "$freecad" --safe-mode --user-cfg "$work/$action-user.cfg" \
        --system-cfg "$work/$action-system.cfg" "$PWD/tools/layout_native.FCMacro"
done
test -s "$work/build.json"
test -s "$work/native.json"
PYTHONPATH="$fc/lib" "$fc/bin/python" -B tools/check_layout_saved.py "$work" --inputs "$inputs"
