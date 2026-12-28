"""Bind four fixed-camera reports to their source and quantify mask uncertainty."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

import numpy as np
from PIL import Image
from scipy import ndimage

from compare_drone_reference import reference_mask


GROUPS = {"video": 10, "stills": 7, "sheet": 10, "dense": 60}
SUPPORTS = ["SupportShaft", "SupportFoot", "SupportSocket", "CentralSupportSeat"]


def digest(path: Path) -> str:
    """Hash inputs in streaming mode, including the CAD mesh."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path: Path) -> dict:
    """Read a JSON document."""
    return json.loads(path.read_bytes())


def diagnose(renders: Path, comparison: Path, images: list, rows: list) -> list:
    """Partition errors by connectivity without changing either scored mask."""
    result = []
    for i, (image, row) in enumerate(zip(images, rows, strict=True)):
        frame = row["source_frame"]
        path = renders / image["path"]
        if digest(path) != image["sha256"] or frame != i*5:
            raise ValueError(f"Missing/stale orbit image at frame {frame}")
        ref = comparison / "reference-frames" / f"frame-{i+1:02d}.png"
        rgb = np.asarray(Image.open(ref).convert("RGB"))
        rm = reference_mask(rgb)
        cm = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 127
        union = int((rm | cm).sum())
        iou = int((rm & cm).sum())/union
        if (iou != row["silhouette_iou"] or int(rm.sum()) != row["reference_foreground_px"]
                or int(cm.sum()) != row["cad_foreground_px"]):
            raise ValueError(f"Independent mask counts differ at {frame}")
        # A hole may be a real opening or a dark surface. Do not score a hole-filled shape.
        internal = cm & ~rm & ndimage.binary_fill_holes(rm)
        result.append(dict(frame=frame, iou=iou, union_px=union,
                           cad_only_px=int((cm & ~rm).sum()), reference_only_px=int((rm & ~cm).sum()),
                           cad_only_in_enclosed_dark_regions_px=int(internal.sum()),
                           reference_lost_at_rgb18_px=int((rm & (rgb.max(2) <= 18)).sum())))
    return result


def audit(work: Path, package: Path, model: Path) -> dict:
    """Check all original images, poses, support exclusions and 60 native frame masks."""
    model_hash = digest(model)
    groups, values = {}, []
    for group, count in GROUPS.items():
        folder = work / f"{group}-comparison"
        report = read(folder / "comparison-report.json")
        renders = work / f"{group}-renders"
        manifest = read(renders / "render-manifest.json")
        ref = package / ("dense-video-audit" if group == "dense" else f"{group}-comparison")
        cameras = read(ref / "cameras.json")
        rows = report["views"]
        if not (len(rows) == len(cameras["views"]) == count
                and report["fcstd_sha256"] == manifest["fcstd_sha256"] == model_hash
                and report["camera_config_sha256"] == manifest["camera_config_sha256"]
                == digest(ref / "cameras.json") == digest(folder / "cameras.json")
                and report["reference_video_sha256"] == cameras["reference_video_sha256"]
                and report["reference_mask_threshold_rgb"] == 10
                and report["excluded_from_cad"] == manifest["excluded_added_support_prefixes"] == SUPPORTS
                and report["render_manifest_sha256"] == digest(renders / "render-manifest.json")
                and [r["view"] for r in rows] == [p["name"] for p in cameras["views"]]
                == [item["view"] for item in manifest["images"]]):
            raise ValueError(f"Binding mismatch in {group}")
        scores = [r["silhouette_iou"] for r in rows]
        values.extend(scores)
        groups[group] = dict(camera_sha256=report["camera_config_sha256"], views=count,
                             mean_iou=mean(scores), min_iou=min(scores), max_iou=max(scores),
                             worst=rows[scores.index(min(scores))]["view"],
                             views_at_95_percent=sum(s >= .95 for s in scores))
        if group == "dense":
            orbit = diagnose(renders, folder, manifest["images"], rows)
    return dict(fcstd_sha256=model_hash, mesh_sha256=digest(work / "meshes.json"),
                groups=groups, weighted_87_mean_iou=mean(values), primary_group="dense",
                reference_mask_threshold_rgb=10, excluded_supports=SUPPORTS,
                method="Unmodified fixed cameras; CAD alpha>127; reference max(RGB)>10 with original morphology",
                caveats=["10 video frames repeat within the 60-frame orbit",
                         "sheet is derived; still-06 is a wireframe",
                         "enclosed dark pixels may be openings or shadows; no score compensation"],
                orbit=orbit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", required=True, type=Path)
    parser.add_argument("--package", type=Path, default=Path("cad/comparison"))
    parser.add_argument("--model", type=Path, default=Path("cad/vintrox.FCStd"))
    args = parser.parse_args()
    result = audit(args.work_dir, args.package, args.model)
    (args.work_dir / "orbit-diagnostics.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["groups"]["dense"])
