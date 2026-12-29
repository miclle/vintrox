"""Archive a complete camera run. Preserve the original pixels, including both failing traces."""

import argparse
import json
from pathlib import Path
import shutil
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

from archive_drone_masks import cad_frames
from compare_drone_nozzles import PARTS, measure
from compare_drone_reference import reference_mask
from drone_camera_projection import initial_pose, project
from explain_drone_differences import inspect
from verify_drone_current_delivery import PINS, SUPPORTS, digest, nozzle_settings, read, require
from verify_layout import CAD, archive_parts
from verify_layout_review import (GROUPS, POINTS, fingerprint, inventory, location, map_parts, nozzle_comparison,
                                  point_results, readings, recount, trace_results, verify_review)

PKG = CAD/"comparison"
MODEL = CAD/"vintrox-layout.FCStd"


def collect_masks(work, path):
    with ZipFile(path, "x") as archive:
        for name, payload in cad_frames("layout", work):
            archive.writestr(ZipInfo(name), payload, ZIP_DEFLATED, 9)
        # Repeat the original whole-image resize and fixed contact-sheet crop.
        for group in ("stills", "sheet"):
            config = read(location(PKG, group)/"cameras.json")
            for pose in config["views"]:
                name = pose["name"]
                size = tuple(pose.get("resolution", config["resolution"]))
                with Image.open(CAD.parent/pose["source_image"]) as img:
                    ref = img.crop(pose["source_crop"]) if "source_crop" in pose else img.copy()
                    ref = ref.resize(size, Image.Resampling.LANCZOS)
                    target = reference_mask(np.asarray(ref.convert("RGB")))
                with Image.open(work/(group+"-renders")/(name+".png")) as cad:
                    require(cad.size == size and cad.mode == "RGBA", "Unexpected CAD frame")
                    alpha = np.asarray(cad.getchannel("A")) > 127
                for key, mask in (("layout", alpha), ("reference", target)):
                    payload = f"P4\n{size[0]} {size[1]}\n".encode() + np.packbits(mask, axis=1).tobytes()
                    archive.writestr(ZipInfo(f"{key}/{name}.pbm"), payload, ZIP_DEFLATED, 9)


def check_run(work, meta, scores, mapping):
    log = read(work/"orbit-diagnostics.json")
    require(log["fcstd_sha256"] == meta["fcstd_sha256"] and log["mesh_sha256"] == digest(work/"meshes.json")
            and log["weighted_87_mean_iou"] == scores["weighted_87"]["layout"], "Unbound orbit report")
    runs = {"mesh_sha256": log["mesh_sha256"], "renders": {}, "ids": {}}
    for group in GROUPS:
        folder = work/(group+"-renders")
        manifest = folder/"render-manifest.json"
        render = read(manifest)
        report = read(work/(group+"-comparison")/"comparison-report.json")
        old = read(location(PKG, group)/"comparison-report.json")
        score = scores["groups"][group]
        require(report["render_manifest_sha256"] == digest(manifest)
                and score["camera_sha256"] == report["camera_config_sha256"] == render["camera_config_sha256"]
                and render["fcstd_sha256"] == report["fcstd_sha256"] == meta["fcstd_sha256"]
                and report["reference_video_sha256"] == scores["video_sha256"]
                and report["excluded_from_cad"] == render["excluded_added_support_prefixes"] == SUPPORTS
                and render["excluded_cad_objects"] == meta["excluded"] and render["rendered_cad_objects"] == 728
                and render["surface_pass"] == "original" and render["compute_device"] == "CPU"
                and not render["mesh_validation_repairs"] and not render["added_artwork"]
                and report["reference_mask_threshold_rgb"] == 10 and report["mask_method"] == old["mask_method"]
                and report["registration"] == old["registration"]
                and report["comparison_script_sha256"] == meta["scripts"]["compare_drone_reference.py"]
                and render["renderer_script_sha256"] == meta["scripts"]["render_drone_concept.py"]
                and log["groups"][group]["mean_iou"] == score["layout_mean"], f"Invalid {group} run")
        for item, row, image in zip(score["views"], report["views"], render["images"], strict=True):
            require(image["view"] == row["view"] == item["view"] and image["path"] == item["view"]+".png"
                    and image["sha256"] == digest(folder/image["path"]) and item["layout_iou"] == row["silhouette_iou"]
                    and item["reference_px"] == row["reference_foreground_px"]
                    and item["layout_px"] == row["cad_foreground_px"], "Render differs from mask")
        runs["renders"][group] = digest(manifest)
    names = [k for k in mapping if k not in meta["excluded"]]
    for group in ("video", "lip", "stills", "nozzle"):
        folder = work/(group+"-ids")
        manifest = folder/"object-id-manifest.json"
        ids = read(manifest)
        camera = location(PKG, "video" if group == "lip" else group)/"cameras.json"
        if group == "nozzle":
            camera = work/"nozzle-cameras.json"
            require(digest(camera) == nozzle_settings(PKG)[2], "Different nozzle camera")
        require(ids["fcstd_sha256"] == meta["fcstd_sha256"] and ids["camera_config_sha256"] == digest(camera)
                and [row["name"] for row in ids["objects"]] == names, f"Wrong ID assembly in {group}")
        for pose, image in zip(read(camera)["views"], ids["images"], strict=True):
            require(image["view"] == pose["name"] and image["path"] == pose["name"]+".png"
                    and digest(folder/image["path"]) == image["sha256"], "Changed ID image")
        runs["ids"][group] = digest(manifest)
    return runs


def nozzle_views(work):
    """Measure installed leaves and split cowls using the same full-frame opaque ID edges."""
    folder = work/"nozzle-ids"
    ids = read(folder/"object-id-manifest.json")["objects"]
    names = [row["name"] for row in ids]
    palette = cKDTree([row["rgb"] for row in ids])
    panel = next(row["vertices"] for row in read(work/"meshes.json")["objects"]
                 if row["name"] == "ScreenPanel210x160x2")
    cameras, marks, _ = nozzle_settings(PKG)
    views = {}
    for pose in cameras["views"]:
        name, size = pose["name"], pose["resolution"]
        focal = pose["lens_mm"]*size[0]/pose["sensor_width_mm"]
        width = float(np.ptp(project(np.asarray(panel), initial_pose(pose), focal, size)[:, 0]))
        with Image.open(folder/(name+".png")) as im:
            require(im.mode == "RGBA" and list(im.size) == size, "Wrong installed nozzle ID resolution")
            rgba = np.asarray(im)
        delta, owners = palette.query(rgba[:, :, :3])
        owners[(delta >= 6) | (rgba[:, :, 3] <= 127)] = -1
        row = {"screen_width_px": width}
        for part, families in PARTS.items():
            annotation = marks[name][part]
            x, y, u, v = annotation["box"]
            row[part] = measure(annotation, families, names, owners, width, Image.new("RGB", (u-x, v-y)))
        views[name] = row
    return views


def collect(work, out):
    parts = archive_parts(MODEL)[0]
    fit = read(CAD/"layout/fit.json")
    mapping = map_parts(CAD, parts, fit)
    require(list(mapping.items()) == list(read(work/"review-map.json").items()), "Unexpected review object order")
    assembly = inventory(CAD, mapping)
    out.mkdir()
    collect_masks(work, out/"masks.zip")
    scores = recount(PKG, out/"masks.zip")
    runs = check_run(work, assembly, scores, mapping)
    local = {k: read(work/Path(source).name) for k, source in POINTS.items()}
    details = read(work/"visible-details.json")
    for report in (*local.values(), details):
        require(report["fcstd_sha256"] == assembly["fcstd_sha256"], "Mixed measurement models")
    for row in local["components"]["views"]:
        group = "video" if row["view"].startswith("video-") else "stills"
        require(row["id_manifest_sha256"] == runs["ids"][group]
                and row["camera_sha256"] == scores["groups"][group]["camera_sha256"]
                and row["source_annotations_sha256"] == PINS["landmarks/components.json"], "Changed component ID")
    require(local["components"]["mesh_sha256"] == runs["mesh_sha256"]
            and local["lips"]["id_manifest_sha256"] == runs["ids"]["lip"]
            and local["lips"]["source_annotations_sha256"] == PINS["side-ring-fit.json"], "Changed lip ID or mesh")
    for key, report in (("loops", local["loops"]), ("details", details)):
        require(report["mesh_sha256"] == runs["mesh_sha256"] and report["id_manifest_sha256"] == runs["ids"]["video"]
                and report["source_annotations_sha256"] == PINS[f"landmarks/{key}.json"], "Changed trace input")
    matching = point_results(PKG, {k: readings(doc["views"]) for k, doc in local.items()})
    nozzles = nozzle_views(work)
    corners = inspect(MODEL, work, out, PKG)["observations"]
    traces = details["views"]
    results = trace_results(PKG, traces, corners)
    require(details["summary"] == {k: results[k] for k in results if k != "changed_rows"}, "Changed trace summary")
    shutil.copyfile(work/"video-comparison/comparison-board.png", out/"comparison-board.png")
    data = {"assembly": assembly, "run": runs, "silhouette": scores, "matching_points": matching,
            "nozzle_views": nozzles, "nozzle_results": nozzle_comparison(PKG, nozzles),
            "trace_results": results, "corners": corners, "traces": traces,
            "files": {p.name: digest(p) for p in sorted(out.iterdir())}}
    data["source_record_sha256"] = fingerprint(data)
    (out/"audit.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps(verify_review(CAD, out, parts=parts, fit=fit), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    collect(args.work, args.out)
