"""Export all installed solids at the exterior review tessellation and in its ID order."""

import FreeCAD as App

import argparse
from pathlib import Path
import json

from layout_catalog import MODEL
from layout_geometry import CAD, INPUT, digest, read, save
from verify_layout import archive_parts, require
from verify_layout_review import map_parts


def export(out):
    model = CAD/MODEL
    parts, _ = archive_parts(model)
    mapping = map_parts(CAD, parts, read(INPUT/"fit.json"))
    document = App.openDocument(str(model))
    try:
        require(document.getObject("BassWarningTriangleInset").AlertAperture, "Missing warning detail")
        with (out/"meshes.json").open("x") as stream:
            stream.write('{"fcstd_sha256":"'+digest(model)+'","native_warning_mark":true,"objects":[')
            for idx, (key, actual) in enumerate(mapping.items()):
                obj = document.getObject(actual)
                vertices, faces = obj.Shape.tessellate(.12)
                require(vertices and faces, f"Empty mesh for {actual}")
                if idx:
                    stream.write(",")
                json.dump({"name": key, "vertices": [list(p) for p in vertices], "faces": faces,
                           "color": [c/255 for c in parts[actual]["rgb"]],
                           "material": getattr(obj, "RenderMaterial", "paint")},
                          stream, separators=(",", ":"))
            stream.write("]}")
    finally:
        App.closeDocument(document.Name)
    save(out/"review-map.json", mapping)
    print(f"Exported {len(mapping)} installed objects")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    export(parser.parse_args().out)
