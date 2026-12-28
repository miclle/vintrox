#!/bin/bash
# Open the saved model in an isolated GUI, compare its native state and capture it.
set -euo pipefail
cd "$(dirname "$0")/.."
model=${1:?Usage: check_drone_display.sh model.FCStd meshes.json new-directory}
mesh=${2:?Missing mesh}
output=${3:?Missing output directory}
freecad=${FREECAD_BIN:-/Applications/FreeCAD.app/Contents/MacOS/FreeCAD}
mkdir "$output"
output=$(cd "$output" && pwd)
python3 - "$model" "$mesh" "$output" <<'PY'
import json
from pathlib import Path
import sys
model, mesh, output = (Path(x).resolve(strict=True) for x in sys.argv[1:])
data = dict(output=str(output/'native-display'),
            models=[dict(name='vintrox', model=str(model), mesh=str(mesh))])
(output/'capture.json').write_text(json.dumps(data))
PY
env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" QT_QPA_PLATFORM=cocoa \
    VINTROX_NATIVE_AUDIT_CONFIG="$output/capture.json" "$freecad" --safe-mode \
    --user-cfg "$output/user.cfg" --system-cfg "$output/system.cfg" \
    "$PWD/tools/verify_drone_native_display.FCMacro"
test -s "$output/native-display/native-display-verification.json"
