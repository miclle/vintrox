"""Render two connected removal stages using the saved layout meshes and original colours."""

import argparse
from pathlib import Path
import json
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from verify_layout import CAD, digest, installed_names, read, require

TOOLS = Path(__file__).parent


def prepare(source, folder, catalog, step, isolated, camera):
    originals = catalog["parts"]
    assembly = {k.removeprefix("Trial_"): k for k in installed_names(originals)}
    members = set(step["members"])
    active = members if isolated else assembly.keys()-set(step["removed_before"])
    require(len(assembly) == 743 and members <= active, "Incomplete service image")
    parts = {assembly[k]: originals[assembly[k]] for k in sorted(active)}
    motion = {"action": step["action"], "moving": sorted(assembly[k] for k in members),
              "delta_mm": step["delta_xyz"]}
    # Isolated core detail is shown at the installed position to reuse the
    # calibrated internal detail camera. No object changes relative position.
    if isolated and step["action"] == "RemoveCore":
        motion = None
    offsets = {}
    if not isolated:
        for name, box in step["parked_boxes"].items():
            saved = originals[assembly[name]]["bounds"]
            offsets[assembly[name]] = [round(x-y, 5) for x, y in zip(box[:3], saved[:3])]
            for i in range(3):
                require(abs(box[i+3]-saved[i+3]-offsets[assembly[name]][i]) < 1e-5, "Resized parked plug")
    if not offsets:
        (folder/"layout.npz").symlink_to(source/"layout.npz")
    else:
        with np.load(source/"layout.npz") as raw:
            arrays = {}
            for name in parts:
                vertices = raw[name+"_v"]
                if name in offsets:
                    vertices += np.asarray(offsets[name], dtype=vertices.dtype)
                arrays[name+"_v"] = vertices
                arrays[name+"_t"] = raw[name+"_t"]
            np.savez(folder/"layout.npz", **arrays)
    data = {"model": catalog["model"], "parts": parts, "motions": {camera: motion}}
    (folder/"views.json").write_text(json.dumps(data))
    return offsets, len(parts)


def run(source, output):
    source = source.resolve()
    catalog = read(source/"views.json")
    proof = CAD/"layout/plugs.json"
    plan = read(proof)
    require(plan["fcstd_sha256"] == catalog["model"] == digest(CAD/"vintrox-layout.FCStd"),
            "Use the saved study for the geometry and the service plan")
    steps = {r["action"]: r for r in plan["together"]["steps"] if "members" in r}
    output.mkdir()
    result = {"model": catalog["model"], "plugs_sha256": digest(proof), "renders": {}}
    blender = os.environ.get("BLENDER_BIN", "/Applications/Blender.app/Contents/MacOS/Blender")
    for title, stage, isolated, camera in (
            ("screen", "AdvanceScreen", False, "closed"), ("ribbon", "AdvanceScreen", True, "nozzle"),
            ("withdraw", "RemoveCore", False, "window"), ("module", "RemoveCore", True, "core"),
            ("reverse", "RemoveCore", True, "back")):
        step = steps[stage]
        with TemporaryDirectory(dir=output) as tmp:
            work = Path(tmp).resolve()
            shifts, count = prepare(source, work, catalog, step, isolated, camera)
            subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1",
                            "--python", str(TOOLS/"render_layout.py"), "--", str(work),
                            "--device", os.environ.get("LAYOUT_DEVICE", "METAL"), "--size", "2200",
                            "--samples", "64", "--shots", camera], check=True)
            run = read(work/"render.json")
            row = run.pop("renders")[camera]
            require(row["count"] == count and digest(work/(camera+".png")) == row["png_sha256"],
                    "Incomplete render")
            shutil.copyfile(work/(camera+".png"), output/(title+".png"))
            result.update(run)
            result["renders"][title] = {**row, "step": step["index"], "parked_translations": shifts}
    (output/"render.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Scratch folder from export_layout_views.py")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.source, args.output)
