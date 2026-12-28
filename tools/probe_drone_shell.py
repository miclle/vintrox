"""Cast rays through the two missed reference marks against the saved BReps.

These hits explain the CAD surface at a mark. They cannot identify a material
or a hidden seam in the source image, and never enter the silhouette score.
"""
import FreeCAD as App
import Part

import json
import math
from pathlib import Path

from verify_drone_current_delivery import SUPPORTS, digest, read, require

CAD = Path(__file__).resolve().parents[1]/'cad'
V = App.Vector


def box_entry(eye, direction, box):
    """Use the bounding box only to skip objects beyond the nearest real hit."""
    lo, hi = 0, math.inf
    for a, b, c, t in zip((box.XMin, box.YMin, box.ZMin), (box.XMax, box.YMax, box.ZMax),
                          eye, direction):
        if abs(t) < 1e-12:
            if not a <= c <= b:
                return math.inf
        else:
            near, far = sorted(((a-c)/t, (b-c)/t))
            lo, hi = max(lo, near), min(hi, far)
    return lo if lo <= hi else math.inf


def first_hit(eye, ray, shapes, boxes):
    """Find the front intersection of all non-support visible geometry."""
    limit = 2400.0
    segment = Part.makeLine(eye, eye+ray*limit)
    best, point, name = limit, None, None
    candidates = sorted((box_entry(eye, ray, box), n) for n, box in boxes.items())
    for distance, item in candidates:
        if distance > best+1e-5:
            break
        for vertex in segment.section(shapes[item]).Vertexes:
            t = (vertex.Point-eye).Length
            if t < best:
                best, point, name = t, vertex.Point, item
    require(point is not None, 'No BRep intersection at the diagnostic sample')
    target = Part.Vertex(point)
    faces = shapes[name].Faces
    gap, index = min((face.distToShape(target)[0], i) for i, face in enumerate(faces))
    require(gap < 1e-5, 'Cannot identify the intersected BRep face')
    face = faces[index]
    normal = face.normalAt(*face.Surface.parameter(point))
    return dict(name=name, face=index+1, distance_mm=round(best, 6),
                point_mm=[round(v, 6) for v in point], normal=[round(v, 6) for v in normal])


def sample(record, cameras, shapes, boxes):
    pose, = [r for r in cameras['views'] if r['source_frame'] == record['frame']]
    require(pose['projection'] == 'PERSP' and not pose.get('roll_degrees', 0), 'Unexpected camera')
    width, height = pose.get('resolution', cameras['resolution'])
    focal = width*pose['lens_mm']/pose['sensor_width_mm']
    eye = V(*pose['eye_mm'])
    front = V(*pose['target_mm'])-eye
    front.normalize()
    right = front.cross(V(0, 0, 1))
    right.normalize()
    up = right.cross(front)
    x, y = record['reference_xy']
    radius = math.ceil(.05*record['screen_width_px'])
    rows = []
    for dx in range(-radius, radius+1):
        ray = front + right*((x+dx+.5-width/2)/focal) + up*((height/2-y-.5)/focal)
        ray.normalize()
        rows.append(dict(dx_px=dx, **first_hit(eye, ray, shapes, boxes)))
    require(rows[radius]['name'] == record['owner'], 'BRep and rendered object ID disagree at mark')
    return dict(frame=record['frame'], reference_xy=[x, y], original_fraction=record['fraction'],
                tolerance_px=.05*record['screen_width_px'], hits=rows)


def main():
    pkg = CAD/'comparison'
    model = CAD/'vintrox.FCStd'
    info = read(CAD/'concept-manifest.json')
    shell = read(pkg/'shell-boundaries.json')
    camera = pkg/'video-comparison/cameras.json'
    require(digest(model) == info['fcstd_sha256'] == shell['fcstd_sha256']
            and digest(camera) == shell['camera_config_sha256'], 'Mismatched model or camera')
    doc = App.openDocument(str(model))
    try:
        shapes = {item['name']: doc.getObject(item['name']).Shape for item in info['features']
                  if item['visible'] and not item['name'].startswith(tuple(SUPPORTS))}
        boxes = {k: shape.optimalBoundingBox(False, False) for k, shape in shapes.items()}
        results = [sample(mark, read(camera), shapes, boxes) for mark in shell['observations']]
    finally:
        App.closeDocument(doc.Name)
    require(digest(model) == info['fcstd_sha256'], 'Source model changed')
    print(json.dumps(dict(fcstd_sha256=digest(model), camera_sha256=digest(camera),
                          script_sha256=digest(Path(__file__)), features=len(shapes),
                          method='Nearest BRep hit through pixel centres, +/- ceil(5% of projected panel width)',
                          limitations='CAD only. No score adjustment or identification of reference materials.',
                          samples=results), indent=2))


if __name__ == '__main__':
    main()
