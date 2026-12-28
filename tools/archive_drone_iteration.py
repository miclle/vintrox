"""Keep one replay recipe, one compact comparison board and numerical evidence."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image


def digest(path: Path) -> str:
    """Return a SHA-256 digest for the evidence manifest."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path: Path) -> dict:
    """Read generated JSON."""
    return json.loads(path.read_bytes())


def archive(work: Path, output: Path) -> None:
    """Collect original readings, including failures, without copying duplicate CAD."""
    recipe = output / "parameters.json"
    build = read(work / "model/build.json")
    model = build["fcstd_sha256"]
    if digest(recipe) != build["recipe_sha256"] or model != digest(work / "model/candidate.FCStd"):
        raise ValueError("Recipe or saved model mismatch")
    shapes = read(work / "readback-verification.json")
    colors = read(work / "export/step-colors.json")
    review = work / "review"
    primary = read(review / "orbit-diagnostics.json")
    components = read(review / "current-component-contours.json")
    loops = read(review / "visible-loop-edges.json")
    lip = read(review / "visible-lip.json")
    details = read(review / "visible-details.json")
    if not all(r["fcstd_sha256"] == model for r in (shapes, colors, primary, components,
                                                   loops, lip, details)):
        raise ValueError("Inconsistent geometry in evidence")
    if shapes["step_sha256"] != colors["step_sha256"] or colors["step_sha256"] != digest(
            work / "export/candidate.step"):
        raise ValueError("Inconsistent STEP in evidence")
    if (output / "audit.json").exists():
        raise FileExistsError("Use a separate directory for each iteration")
    frames = []
    board = Image.new("RGB", (940, 215*10))
    for index, frame in enumerate((0, 30, 60, 90, 120, 150, 160, 180, 210, 270)):
        row = primary["orbit"][frame//5]
        name = f"video-{frame//30:02d}" if frame % 30 == 0 else f"orbit-{frame:03d}"
        card = review / "dense-comparison" / f"{name}-comparison.png"
        with Image.open(card) as image:
            board.paste(image.resize((940, 215), Image.Resampling.LANCZOS), (0, index*215))
        frames.append(dict(frame=frame, iou=row["iou"], comparison_sha256=digest(card)))
    board_path = output / "comparison.png"
    board.save(board_path)
    summary = dict(build=build, saved_readback=shapes, step_colors=colors,
                   fixed_camera_groups=primary["groups"], weighted_87=primary["weighted_87_mean_iou"],
                   mesh_sha256=primary["mesh_sha256"], board_sha256=digest(board_path), frames=frames,
                   orbit=[[r["frame"], r["iou"]] for r in primary["orbit"]],
                   components=components["summary"],
                   component_maxima=[[r["view"], r["component"], r["max_screen_fraction"]]
                                     for r in components["views"]],
                   lip_maxima=[[r["view"], r["objects"]["SpeakerOuterLip"+r["side"]]["max_screen_fraction"]]
                               for r in lip["views"]],
                   loop_maxima=[[r["source_frame"], r["side"],
                                 r["measurements"][-1]["max_fraction_projected_screen_width"]]
                                for r in loops["views"]],
                   details=details["summary"], marks_sha256=details["source_annotations_sha256"],
                   detail_maxima=[[r["frame"], r["part"], r["max_screen_fraction"]]
                                  for r in details["views"]])
    (output / "audit.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("iteration", type=Path)
    args = parser.parse_args()
    archive(args.work, args.iteration)
