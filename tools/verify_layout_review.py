"""Recount the assembled layout from the saved masks and original camera records."""

import hashlib
import json
import math
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

from verify_drone_current_delivery import (MASKS, PINS, SUPPORTS, digest, mask_bits, native_colors,
                                           nozzle_results, nozzle_settings, panel_span, read, require, same)
from verify_layout import CAD, archive_parts, installed_names

GROUPS = {"video": 10, "stills": 7, "sheet": 10, "dense": 60}
POINTS = {"components": "current-component-contours.json", "lips": "side-lip/visible-lip.json",
          "loops": "visible-loop-edges.json"}
SCRIPTS = ("export_layout_review.py", "review_layout.sh", "collect_layout_review.py", "verify_layout_review.py",
           "archive_drone_masks.py", "drone_camera_projection.py", "drone_materials.py",
           "render_drone_concept.py", "compare_drone_reference.py", "compare_drone_nozzles.py",
           "render_drone_object_ids.py",
           "recompute_drone_component_contours.py", "measure_drone_visible_lip.py",
           "measure_drone_details.py", "audit_drone_silhouettes.py", "explain_drone_differences.py")


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def map_parts(cad, parts, fit):
    """Bind indexed mesh names to the actual assembly, preserving each parent's family."""
    original, _ = native_colors(cad/"vintrox.FCStd")
    population = installed_names(parts)
    names = {n: "Trial_"+n if n in fit["changed_shell_parts"] else n for n in original}
    for child, parent in fit["inserts"].items():
        names[parent+"__"+child] = "Trial_"+child
    names.update({n: n for n in sorted(population-set(names.values()))})
    require(len(original) == 673 and len(population) == len(names) == 743
            and set(names.values()) == population, "Incomplete installed geometry")
    return names


def inventory(cad, mapping):
    excluded = [k for k in mapping if k.startswith(tuple(SUPPORTS))]
    require(len(excluded) == 13, "Support set changed")
    return {"fcstd_sha256": digest(cad/"vintrox-layout.FCStd"), "exterior_sha256": digest(cad/"vintrox.FCStd"),
            "fit_sha256": digest(cad/"layout/fit.json"), "ordered_names_sha256": fingerprint(list(mapping.items())),
            "installed": len(mapping), "excluded": excluded, "rendered": len(mapping)-len(excluded),
            "scripts": {s: digest(Path(__file__).parent/s) for s in SCRIPTS}}


def location(pkg, group):
    return pkg/("dense-video-audit" if group == "dense" else group+"-comparison")


def still_bits(archive, name, size):
    w, h = size
    header = f"P4\n{w} {h}\n".encode()
    stride = (w+7)//8
    require(archive.getinfo(name).file_size == len(header)+stride*h, "Invalid still mask size")
    payload = archive.read(name)
    bits = payload[len(header):]
    require(payload.startswith(header) and not any(x & ((1 << (-w % 8))-1) for x in bits[stride-1::stride]),
            "Invalid still mask or padding")
    return int.from_bytes(bits, "big")


def recount(pkg, masks):
    """Each camera uses its native canvas. The repeated video views reuse the same masks."""
    prior = pkg/"orbit-masks.zip"
    require(digest(prior) == MASKS, "Changed exterior masks")
    baseline = read(pkg/"baseline/orbit-diagnostics.json")
    selected = read(pkg.parent/"concept-manifest.json")["revision"]
    root = pkg.parents[1]
    video = digest(root/"references/alexander-shevchuk-drone/video-cam.mp4")
    sources, groups, changes, scores, originals = set(), {}, [], [], []
    with ZipFile(prior) as old, ZipFile(masks) as new:
        expected = {f"layout/{f:03}.pbm" for f in range(0, 300, 5)}
        for group, count in GROUPS.items():
            directory = location(pkg, group)
            cameras = read(directory/"cameras.json")
            report = read(directory/"comparison-report.json")
            identity = digest(directory/"cameras.json")
            require(identity == baseline["groups"][group]["camera_sha256"] == report["camera_config_sha256"]
                    and cameras["reference_video_sha256"] == video and len(cameras["views"]) == count,
                    f"Camera drift in {group}")
            rows = []
            for pose, ref in zip(cameras["views"], report["views"], strict=True):
                name = pose["name"]
                require(ref["view"] == name, "Changed source order")
                if "source_image" in pose:
                    path = root/pose["source_image"]
                    require(digest(path) == pose["source_sha256"], f"Stale reference {path}")
                    sources.add(path)
                    size = pose.get("resolution", cameras["resolution"])
                    expected.update(f"{prefix}/{name}.pbm" for prefix in ("reference", "layout"))
                    a, c = (still_bits(new, f"{prefix}/{name}.pbm", size) for prefix in ("reference", "layout"))
                else:
                    f = pose["source_frame"]
                    require(f == len(rows)*(5 if group == "dense" else 30), "Missing orbit frame")
                    a, b = (mask_bits(old, key, f) for key in ("reference", selected))
                    c = mask_bits(new, "layout", f)
                    require((a & b).bit_count()/(a | b).bit_count() == ref["silhouette_iou"], "Stale exterior IoU")
                    if group == "dense":
                        diff = b ^ c
                        changes.append({"frame": f, "changed_px": diff.bit_count(),
                                        "corrected_px": (diff & (a ^ b)).bit_count(),
                                        "new_error_px": (diff & (a ^ c)).bit_count()})
                require(a.bit_count() == ref["reference_foreground_px"] and c, f"Stale mask at {name}")
                iou = (a & c).bit_count()/(a | c).bit_count()
                rows.append({"view": name, "reference_px": a.bit_count(), "layout_px": c.bit_count(),
                             "exterior_iou": ref["silhouette_iou"], "layout_iou": iou})
                originals.append(ref["silhouette_iou"])
                scores.append(iou)
            values = [r["layout_iou"] for r in rows]
            groups[group] = {"camera_sha256": identity, "exterior_mean": mean(r["exterior_iou"] for r in rows),
                             "layout_mean": mean(values), "at_95_percent": sum(x >= .95 for x in values),
                             "worst": rows[values.index(min(values))]["view"], "views": rows}
        require(len(new.namelist()) == len(expected) and set(new.namelist()) == expected,
                "Missing or duplicate silhouette")
    require(len(sources) == 8 and groups["video"]["views"] == groups["dense"]["views"][::6],
            "Incomplete sources or inconsistent duplicate frames")
    deltas = [r["layout_iou"]-r["exterior_iou"] for r in groups["dense"]["views"]]
    return {"video_sha256": video, "formal_masks_sha256": MASKS, "groups": groups,
            "weighted_87": {"exterior": mean(originals), "layout": mean(scores)},
            "orbit": {"mean_delta": mean(deltas), "improved": sum(v > 0 for v in deltas),
                      "equal": deltas.count(0), "worse": sum(v < 0 for v in deltas),
                      "largest_change": max(changes, key=lambda r: r["changed_px"])["frame"],
                      **{k: sum(r[k] for r in changes) for k in ("changed_px", "corrected_px", "new_error_px")},
                      "changes": changes}}


def readings(value):
    """Remove only file bindings. Retain marks, projected widths, pixel coordinates and distances."""
    if isinstance(value, dict):
        return {k: readings(v) for k, v in value.items() if not k.endswith("_sha256")}
    if isinstance(value, list):
        return [readings(v) for v in value]
    return value


def point_results(pkg, groups):
    results = {}
    for group, source in POINTS.items():
        rows = groups[group]
        require(rows == readings(read(pkg/source)["views"]), f"Changed {group} observations")
        values = []
        for row in rows:
            if group == "components":
                v = row["max_screen_fraction"]
            elif group == "loops":
                v = row["measurements"][0]["max_fraction_projected_screen_width"]
            else:
                v = row["objects"]["SpeakerOuterLip"+row["side"]]["max_screen_fraction"]
            values.append(v)
        results[group] = {"readings_sha256": fingerprint(rows), "observations": len(rows),
                          "points": sum(len(r["reference_px"]) for r in rows),
                          "within_5_percent": sum(v <= .05 for v in values), "max_fraction": max(values)}
    require([r["points"] for r in results.values()] == [140, 56, 96], "Changed point count")
    return results


def nozzle_comparison(pkg, views):
    """Keep the installed measurements even if an opening moves a visible edge."""
    settings, marks, camera = nozzle_settings(pkg)
    formal = read(pkg/"nozzles/after/measurements.json")
    require(formal["native_camera_sha256"] == camera
            and formal["fcstd_sha256"] == digest(pkg.parent/"vintrox.FCStd")
            and formal["landmarks_sha256"] == PINS["landmarks/nozzles.json"], "Stale formal nozzle study")
    result = nozzle_results(settings, marks, views)
    original = formal["views"]
    nozzle_results(settings, marks, original)
    changes = []
    for name in marks:
        for part in ("rear", "lower"):
            for edge in ("mouth", "tips"):
                a = original[name][part][edge]["nearest_xy"]
                b = views[name][part][edge]["nearest_xy"]
                changes.extend([name, part, edge, i, x, y] for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y)
    return {**result, "camera_sha256": camera, "changed_nearest_points": changes}


def trace_results(pkg, traces, corners):
    cameras = read(location(pkg, "video")/"cameras.json")
    widths = {p["source_frame"]: panel_span(p, cameras["resolution"]) for p in cameras["views"]}
    marks = read(pkg/"landmarks/details.json")["views"]
    formal = read(pkg/"visible-details.json")["views"]
    misses, differences = [], []
    for i, (row, mark, old) in enumerate(zip(traces, marks, formal, strict=True)):
        frame, name = mark["frame"], mark["part"]
        require((frame, name) == (row["frame"], row["part"]) and row["closed"] == bool(mark.get("closed"))
                and row["check"] == bool(mark.get("check")) and row["marks"] == len(mark["xy"])
                and row["samples"] == old["samples"] and row["closed"] == ("max_reverse_px" in row)
                and 0 <= row["max_mark_px"] <= row["max_trace_px"] and 0 <= row["trace_p95_px"] <= row["max_trace_px"]
                and (not row["closed"] or 0 <= row["reverse_p95_px"] <= row["max_reverse_px"]),
                f"Missing trace or samples at row {i}")
        peak = max(row["max_trace_px"], row.get("max_reverse_px", 0))
        require(same(widths[frame], row["screen_width_px"])
                and same(peak/widths[frame], row["max_screen_fraction"]), f"Invalid fraction at row {i}")
        if row != old:
            differences.append([i, frame, name, old["max_screen_fraction"], row["max_screen_fraction"]])
        if row["max_screen_fraction"] > .05:
            misses.append(row)
    for miss, corner in zip(misses, corners, strict=True):
        require(miss["part"] == "shell" and miss["frame"] == corner["frame"]
                and miss["worst_reference_xy"] == corner["reference_xy"]
                and miss["max_screen_fraction"] == corner["fraction"]
                and same(math.dist(corner["reference_xy"], corner["nearest_xy"]), miss["max_trace_px"])
                and miss["max_trace_px"] == corner["max_px"] and miss["screen_width_px"] == corner["screen_width_px"],
                "Unexplained missed trace")
    return {"traces": len(traces), "marks": sum(r["marks"] for r in traces),
            "closed": sum(r["closed"] for r in traces), "within_5_percent": len(traces)-len(misses),
            "max_screen_fraction": max(r["max_screen_fraction"] for r in traces), "changed_rows": differences}


def verify_review(cad=CAD, directory=None, *, parts=None, fit=None):
    pkg = cad/"comparison"
    folder = directory or cad/"layout/review"
    data = read(folder/"audit.json")
    parts = parts or archive_parts(cad/"vintrox-layout.FCStd")[0]
    fit = fit or read(cad/"layout/fit.json")
    require(data["assembly"] == inventory(cad, map_parts(cad, parts, fit)), "Wrong model, scripts or excluded parts")
    files = {"masks.zip", "comparison-board.png", "shell-boundaries.png"}
    require(files == data["files"].keys() and all(digest(folder/k) == data["files"][k] for k in files),
            "Stale review file")
    require(all(digest(pkg/k) == v for k, v in PINS.items()), "Changed reference annotations")
    require(recount(pkg, folder/"masks.zip") == data["silhouette"], "Incorrect mask readings")
    local = {k: readings(read(pkg/source)["views"]) for k, source in POINTS.items()}
    require(point_results(pkg, local) == data["matching_points"], "Changed point comparison")
    require(nozzle_comparison(pkg, data["nozzle_views"]) == data["nozzle_results"], "Changed nozzle comparison")
    require(trace_results(pkg, data["traces"], data["corners"]) == data["trace_results"], "Trace summary differs")
    require(data["run"]["renders"].keys() == GROUPS.keys()
            and data["run"]["ids"].keys() == {"video", "stills", "lip", "nozzle"}
            and data["source_record_sha256"] == fingerprint({k: v for k, v in data.items()
                                                            if k != "source_record_sha256"}), "Stale review metadata")
    orbit = data["silhouette"]["groups"]["dense"]
    return {"views": len(orbit["views"]), "mean_iou": orbit["layout_mean"],
            "orbit_target_met": orbit["layout_mean"] >= .95, "unchanged_marked_points": 292,
            "traces_within_5_percent": data["trace_results"]["within_5_percent"],
            "nozzle_profiles": data["nozzle_results"]["within_5_percent"],
            "changed_nozzle_points": len(data["nozzle_results"]["changed_nearest_points"])}


if __name__ == "__main__":
    print(json.dumps(verify_review(), indent=2))
