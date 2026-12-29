"""Blender Cycles review passes, using the saved triangles at their assembly coordinates."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drone_materials
from render_drone_concept import area_light, material

# Camera vector from target, target in mm, square span in mm
FRONT = ((.68, -1, .41), (-1.3, 124, 157), 662)
DETAIL = ((.68, -1, .47), (-2.6, 110, 155.4), 335)
VIEWS = {
    "window": ((1.45, -.82, .46), (-12, 91, 150), 650),
    "hatch": ((.52, -1, .66), (2.5, 122, 164), 696),
    "nozzle": ((-1.1, 1, .13), (.3, 117, 144), 625),
    "closed": FRONT, "opened": FRONT, "core": DETAIL, "looms": DETAIL,
    "back": ((-.8, 1, .46), (-3.2, 113, 166.6), 338),
    "entry": ((.35, -1, 1.36), (0, 79, 259), 202),
    "sockets": ((-.31, 1, .36), (0, 240, 208), 202),
}


def make_mesh(name, xyz, tris):
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set("co", (xyz*.001).ravel())
    mesh.loops.add(tris.size)
    mesh.loops.foreach_set("vertex_index", tris.ravel())
    mesh.polygons.add(len(tris))
    mesh.polygons.foreach_set("loop_start", np.arange(len(tris), dtype="int32")*3)
    mesh.update(calc_edges=True)
    mesh.validate(clean_customdata=True)
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), dtype=bool))
    mesh.set_sharp_from_angle(angle=math.radians(36))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def visible(key, row, shot):
    group = row["group"]
    if group in ("original", "service", "motion", "pull", "space", "access", "diagnosis", "passage"):
        return False
    if shot in ("closed", "entry", "sockets", "window", "hatch", "nozzle"):
        return True
    if group == "panel":
        return False
    if group not in ("trial", "base", "shell"):
        if shot == "looms":
            if key in ("PiTop", "PiBack"):
                return False
            return group in ("wires", "plugs", "pi", "usb", "rear", "power", "sound") or key in (
                "BackFlex", "AdapterEnd")
        return True
    if shot != "opened":
        return False
    # An open view by part visibility, without translating or distorting anything.
    xmin, ymin, zmin, xmax, ymax, zmax = row["bounds"]
    return (group == "base" or zmax < 62 or zmin >= 264 or ymin > 190
            or xmax < -97 or key.startswith(("Handle", "Rear", "BassNozzle", "NozzlePetal")))


def finish(key, row):
    color = tuple(v/255 for v in row["rgb"])
    if row["group"] in ("panel", "shell", "base", "trial"):
        return drone_materials.material(color, row["finish"], key.removeprefix("Trial_"))
    if row["group"] == "wires":
        return material(color, "cable")
    if key in ("Drive", "PiNetwork", "PiUsb2", "PiUsb3", "PiHdmiA", "PiHdmiB", "PiC"):
        return material(color, "cast_metal")
    return material(color, "rubber" if row["group"] == "plugs" else "paint")


def setup(opts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if opts.device == "METAL":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        if not any(device.type == "METAL" for device in prefs.devices):
            raise RuntimeError("No Metal GPU. Set LAYOUT_DEVICE=CPU.")
        for device in prefs.devices:
            device.use = device.type == "METAL"
        scene.cycles.device = "GPU"
    scene.cycles.samples = opts.samples
    scene.cycles.seed = 14
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.resolution_x = scene.render.resolution_y = opts.size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -.3
    scene.world = bpy.data.worlds.new("Warm neutral studio")
    scene.world.color = (.23, .24, .26)
    area_light("Softbox", (430, -460, 750), 15, .55, (1, .88, .75))
    area_light("Fill", (-530, -185, 450), 10.5, .44, (.77, .87, 1))
    area_light("Edge", (115, 685, 540), 24, .43, (.9, .95, 1))
    area_light("Front", (-60, -540, 120), 4, .55, (1, .95, .86))
    area_light("Back", (-450, 565, 120), 5, .45, (1, .75, .64))
    area_light("Cable edge", (620, -65, 170), 4, .33, (.66, .83, 1))
    camera = bpy.data.objects.new("LayoutCamera", bpy.data.cameras.new("Ortho"))
    bpy.context.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    camera.data.clip_start = .005
    camera.data.clip_end = 4
    scene.camera = camera
    return scene, camera


def render(opts):
    data = json.loads((opts.work/"views.json").read_text())
    scene, cam = setup(opts)
    objects = {}
    with np.load(opts.work/"layout.npz") as arrays:
        for key, row in data["parts"].items():
            if not any(visible(key, row, view) for view in opts.shots):
                continue
            obj = make_mesh(key, arrays[key+"_v"], arrays[key+"_t"])
            obj.data.materials.append(finish(key, row))
            objects[key] = obj
    result = {"model": data["model"], "samples": opts.samples, "size": opts.size,
              "device": opts.device, "blender": bpy.app.version_string, "renders": {}}
    for name in opts.shots:
        direction, at, span = VIEWS[name]
        direction = Vector(direction).normalized()
        cam.location = Vector(at)*.001 + direction*1.8
        cam.data.ortho_scale = span/1000
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        motion = data["motions"].get(name)
        moving = set(motion["moving"]) if motion else set()
        keys = []
        for key, obj in objects.items():
            obj.hide_render = not visible(key, data["parts"][key], name)
            obj.location = Vector(motion["delta_mm"])*.001 if key in moving else (0, 0, 0)
            if not obj.hide_render:
                keys.append(key)
        if moving.difference(keys):
            raise ValueError("Missing members in "+name)
        bpy.context.view_layer.update()
        target = opts.work/(name+".png")
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        result["renders"][name] = {"view": VIEWS[name], "count": len(keys), "motion": motion,
                                   "objects_sha256": hashlib.sha256("\n".join(sorted(keys)).encode()).hexdigest(),
                                   "png_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
        (opts.work/"render.json").write_text(json.dumps(result, indent=2)+"\n")


parser = argparse.ArgumentParser()
parser.add_argument("work", type=Path)
parser.add_argument("--device", choices=["CPU", "METAL"], default="CPU")
parser.add_argument("--size", type=int, default=2000)
parser.add_argument("--samples", type=int, default=56)
parser.add_argument("--shots", choices=VIEWS, nargs="+", default=list(VIEWS))
render(parser.parse_args(sys.argv[sys.argv.index("--")+1:]))
