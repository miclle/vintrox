"""Measure the original loop marks and independent visible detail outlines.

The reference pixels never follow the CAD. Both measurements use opaque ID
renders with the same cameras and all non-support geometry. Open traces do
not assert anything about edges outside the observed arc.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

from drone_camera_projection import initial_pose, project


def digest(path: Path) -> str:
    """Hash a saved input without buffering a whole mesh archive."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def interpolate(points: np.ndarray, closed: bool) -> np.ndarray:
    """Sample every traced segment with at most one pixel between samples."""
    if closed:
        points = np.vstack((points, points[0]))
    return np.vstack([np.linspace(start, end, max(2, int(np.ceil(np.linalg.norm(end - start))) + 1))
                      for start, end in zip(points, points[1:])])


class Observations:
    """Read a saved model and its fixed-camera object ID images."""

    def __init__(self, package: Path, work: Path, model: Path, group: str) -> None:
        self.folder = work / f"{group}-ids"
        manifest = self.folder / "object-id-manifest.json"
        self.ids = json.loads(manifest.read_text())
        cameras = package / f"{group}-comparison/cameras.json"
        config = json.loads(cameras.read_text())
        self.size = config["resolution"]
        self.views = {p["source_frame"]: p for p in config["views"]}
        self.images = {i["view"]: i for i in self.ids["images"]}
        self.binding = dict(fcstd_sha256=digest(model), camera_config_sha256=digest(cameras),
                            id_manifest_sha256=digest(manifest))
        mesh_file = work / "meshes.json"
        mesh = json.loads(mesh_file.read_bytes())
        if (self.ids["fcstd_sha256"] != self.binding["fcstd_sha256"]
                or mesh["fcstd_sha256"] != self.binding["fcstd_sha256"]
                or self.ids["camera_config_sha256"] != self.binding["camera_config_sha256"]):
            raise ValueError("Model, mesh or fixed cameras differ from ID render")
        self.binding["mesh_sha256"] = digest(mesh_file)
        self.screen = np.asarray(next(obj["vertices"] for obj in mesh["objects"]
                                      if obj["name"] == "ScreenPanel210x160x2"))
        self.names = [obj["name"] for obj in self.ids["objects"]]
        excluded = ("SupportShaft", "SupportSocket", "SupportFoot", "CentralSupportSeat")
        if self.names != [o["name"] for o in mesh["objects"] if not o["name"].startswith(excluded)]:
            raise ValueError("ID objects differ from saved non-support geometry")
        self.palette = cKDTree([obj["rgb"] for obj in self.ids["objects"]])
        self.cache = {}
        self.panels = {}
        self.reference_dir = work / "video-comparison/reference-frames"

    def image(self, frame: int) -> tuple[np.ndarray, float]:
        """Return per-pixel visible owners and the projected panel's x-span."""
        if frame not in self.cache:
            pose = self.views[frame]
            rec = self.images[pose["name"]]
            path = self.folder / rec["path"]
            if digest(path) != rec["sha256"]:
                raise ValueError(f"Stale ID image for frame {frame}")
            rgba = np.asarray(Image.open(path).convert("RGBA"))
            size = pose.get("resolution", self.size)
            if list(rgba.shape[:2][::-1]) != size:
                raise ValueError(f"ID resolution differs at frame {frame}")
            dist, idx = self.palette.query(rgba[:, :, :3])
            idx[(rgba[:, :, 3] <= 127) | (dist >= 6)] = -1
            focal = pose["lens_mm"] * size[0] / pose["sensor_width_mm"]
            width = float(np.ptp(project(self.screen, initial_pose(pose), focal, size)[:, 0]))
            if width <= 0:
                raise ValueError("Degenerate projected screen width")
            self.cache[frame] = idx.astype(np.int16), width
        return self.cache[frame]

    def draw_trace(self, frame: int, edge: np.ndarray, reference: np.ndarray,
                   closed: bool, check: bool) -> None:
        """Superimpose the fixed reference traces and ID boundaries at native scale."""
        if frame not in self.panels:
            path = self.reference_dir / f"frame-{frame//30+1:02d}.png"
            self.panels[frame] = Image.open(path).convert("RGB")
        panel = self.panels[frame]
        draw = ImageDraw.Draw(panel)
        draw.point([tuple(p) for p in edge.tolist()], fill=(0, 255, 255))
        pts = [tuple(p) for p in reference.tolist()]
        draw.line(pts + pts[:int(closed)], fill=(255, 60, 120), width=2)
        for x, y in pts:
            draw.ellipse((x-2, y-2, x+2, y+2), fill=(255, 225, 0))
        draw.text((7, 5), f"{frame:03d}" + (" check" if check else ""), fill="white",
                  stroke_width=2, stroke_fill="black")

    def save_board(self, path: Path) -> None:
        """Keep all sampled directions, without cropping or changing aspect ratio."""
        width, height = self.size
        board = Image.new("RGB", (width*3, height*3), (18, 20, 22))
        for index, frame in enumerate(sorted(self.panels)):
            board.paste(self.panels[frame], (width*(index%3), height*(index//3)))
        if len(self.panels) == 8:
            draw = ImageDraw.Draw(board)
            lines = [("VINTROX    /    DETAIL CHECK", "white", 48),
                     ("Fixed video cameras    ·    940 × 800", "#B0BAC1", 35),
                     ("CAD visible boundary", "#00FFFF", 41),
                     ("Reference trace", "#FF497E", 41),
                     ("Original reference points", "#FFE100", 41),
                     ("Tolerance   5% of projected panel width", "#B0BAC1", 33),
                     ("Opaque object IDs    ·    visible arcs only", "#B0BAC1", 33)]
            for i, (line, color, size) in enumerate(lines):
                draw.text((2*width+62, 2*height+70+94*i), line, fill=color, font_size=size)
        board.resize((width*3//2, height*3//2), Image.Resampling.LANCZOS).save(path)

    def measure(self, row: dict, prefixes: tuple[str, ...], loop: bool = False) -> dict:
        """Keep all original marks, including those falling on an occluder."""
        frame = row["frame"]
        owners, width = self.image(frame)
        members = np.array([name.startswith(prefixes) for name in self.names] + [False])
        mask = members[owners]
        if not mask.any():
            raise ValueError(f"No visible edge for {prefixes} at frame {frame}")
        if not loop:
            mask = ndimage.binary_fill_holes(mask)
        y, x = np.nonzero(mask ^ ndimage.binary_erosion(mask))
        edge = np.column_stack((x, y))
        points = np.array(row["xy"])
        tree = cKDTree(edge)
        distances, nearest = tree.query(points)
        sampled = owners[points[:, 1], points[:, 0]]
        measured = dict(rms_px=float(np.sqrt(np.mean(distances**2))),
                        max_px=float(distances.max()), distance_px=distances.tolist(),
                        max_fraction_projected_screen_width=float(distances.max()/width),
                        visible_object_at_observation=[self.names[i] if i >= 0 else "background"
                                                       for i in sampled],
                        nearest_visible_boundary_px=edge[nearest].tolist())
        if loop:
            return dict(source_frame=frame, side=row["side"], reference_px=row["xy"],
                        projected_screen_horizontal_span_px=width,
                        measurements=[dict(model="saved", **self.binding, **measured)])
        closed = bool(row.get("closed"))
        self.draw_trace(frame, edge, points, closed, row.get("check", False))
        samples = interpolate(points, closed)
        forward = tree.query(samples)[0]
        result = dict(part=row["part"], frame=frame, screen_width_px=width,
                      closed=closed, check=bool(row.get("check")), marks=len(points), samples=len(samples),
                      max_mark_px=measured["max_px"], max_trace_px=float(forward.max()),
                      trace_p95_px=float(np.percentile(forward, 95)),
                      worst_reference_xy=samples[np.argmax(forward)].tolist())
        maximum = float(forward.max())
        if closed:
            reverse = cKDTree(samples).query(edge)[0]
            result.update(max_reverse_px=float(reverse.max()),
                          reverse_p95_px=float(np.percentile(reverse, 95)),
                          worst_cad_xy=edge[np.argmax(reverse)].tolist())
            maximum = max(maximum, float(reverse.max()))
        result["max_screen_fraction"] = maximum/width
        return result


def main() -> None:
    """Write compact diagnostics, never change the input model or annotations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=Path("cad/comparison"))
    parser.add_argument("--work-dir", required=True, type=Path)
    parser.add_argument("--model", type=Path, default=Path("cad/vintrox.FCStd"))
    args = parser.parse_args()
    obs = Observations(args.package, args.work_dir, args.model, "video")
    for kind in ("loops", "details"):
        marks = args.package / "landmarks" / f"{kind}.json"
        data = json.loads(marks.read_text())
        report = dict(**obs.binding, source_annotations_sha256=digest(marks),
                      script_sha256=digest(Path(__file__)), views=[])
        for row in data["views"]:
            if kind == "loops":
                name = "UnderbodyLoop1" if row["side"] == 1 else "UnderbodyLoop0"
                trace = dict(frame=row["source_frame"], xy=row["reference_px"], side=row["side"])
                result = obs.measure(trace, (name,), loop=True)
            else:
                result = obs.measure(row, tuple(data["families"][row["part"]]))
            report["views"].append(result)
        if kind == "loops":
            filename = "visible-loop-edges.json"
            report["method"] = "Original manual marks to visible opaque loop edges, including occlusions"
        else:
            filename = "visible-details.json"
            report["method"] = ("Manual video polylines sampled at <=1 px to visible family boundaries. "
                                "Closed contours also measure every CAD exterior edge back to the trace. "
                                "Hole filling isolates the local outline only. Whole-model IoU is unchanged.")
            rows = report["views"]
            report["summary"] = dict(traces=len(rows), marks=sum(r["marks"] for r in rows),
                                     closed=sum(r["closed"] for r in rows),
                                     within_5_percent=sum(r["max_screen_fraction"] <= .05 for r in rows),
                                     max_screen_fraction=max(r["max_screen_fraction"] for r in rows))
            board = args.work_dir / "detail-board.png"
            obs.save_board(board)
            report["board_sha256"] = digest(board)
            print(report["summary"])
        report["limitations"] = ["manual edges and opaque ID occlusions", "visible portions only",
                                 "projected panel width varies with view", "no physical acceptance"]
        (args.work_dir / filename).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
