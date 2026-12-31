"""Section the actual trimmed outer wall in FCStd and STEP at the loft stations."""
import FreeCAD as App
import Part

import argparse
import json
from pathlib import Path

from verify_drone_current_delivery import check_pod_sections, digest, read

V = App.Vector


def station(face, center, normal):
    """A plane cut can have several disjoint arcs near the shell and side plate."""
    u = normal.cross(V(0, 1, 0)).normalize()
    v = normal.cross(u)
    corners = [center+u*a+v*b for a, b in ((-40, -40), (40, -40), (40, 40), (-40, 40), (-40, -40))]
    cut = face.section(Part.Face(Part.makePolygon(corners)))
    radii = [(p-center).Length for edge in cut.Edges for p in edge.discretize(Number=361)]
    return dict(arcs=len(cut.Edges), length_mm=cut.Length, min_radius_mm=min(radii), max_radius_mm=max(radii))


def probe(cad):
    model, step = cad/'vintrox.FCStd', cad/'vintrox.step'
    recipe = cad/read(cad/'concept-manifest.json')['recipe']
    params = read(recipe)['nozzles']['lower']
    tilt, rake = params['tilt_rake_deg']
    rotation = App.Rotation(V(1, 0, 0), 180-rake).multiply(App.Rotation(V(0, 1, 0), tilt))
    seat = App.Placement(V(*params['rim_xyz_mm']), rotation)
    doc = App.openDocument(str(model.resolve()))
    try:
        root_frame = seat.inverse().multiply(doc.LowerPod_001.Placement)
        root = root_frame.Rotation.multVec(V(0, 0, 1))
        end = rotation.multVec(V(0, 0, 1))
        solids = Part.read(str(step.resolve())).Solids
        sections = {}
        for side, name in ((1, 'LowerPod_001'), (-1, 'LowerPod_1')):
            body, = doc.getObject(name).Shape.Solids
            ref = body.CenterOfMass
            imported, = (obj for obj in solids if (obj.CenterOfMass-ref).Length < .02)
            # The outside skin is the largest face of this one-piece housing.
            walls = {key: max(obj.Faces, key=lambda f: f.Area)
                     for key, obj in [('fcstd', body), ('step', imported)]}
            rows = []
            if params.get('oval_sections'):
                taper = params.get('rim_taper_mm', 1.78)
                local = (
                    ('rim-start', 'circle', V(0, 0, -7.3), None, params['cuff_radius_mm']-taper),
                    ('rim-seat', 'circle', V(0, 0, -2.3), None, params['cuff_radius_mm']),
                    ('rim-roll-a', 'circle', V(0, 0, -.87), None, params['cuff_radius_mm']-.39),
                    ('rim-roll-b', 'circle', V(0, 0, -.24), None, params['cuff_radius_mm']-1.04),
                    ('rim-face', 'circle', V(0, 0, 0), None, params['cuff_radius_mm']-1.98),
                )
                for label, kind, local_center, local_normal, target in local:
                    center = seat.multVec(local_center)
                    normal = seat.Rotation.multVec(local_normal or V(0, 0, 1))
                    center.x *= side
                    normal.x *= side
                    rows.append(dict(label=label, kind=kind, target_radius_mm=target,
                                     **{key: station(face, center, normal) for key, face in walls.items()}))
            else:
                for x, y, z, radius, weight in params['tube_sections_xyz_radius_root_weight']:
                    normal = (root*weight+end*(1-weight)).normalize()
                    center = seat.multVec(V(x, y, z))
                    normal.x *= side
                    center.x *= side
                    rows.append(dict(local_z_mm=z, radius_mm=radius,
                                     **{key: station(face, center, normal) for key, face in walls.items()}))
            sections[name] = rows
    finally:
        App.closeDocument(doc.Name)
    result = dict(fcstd_sha256=digest(model), step_sha256=digest(step), recipe_sha256=digest(recipe),
                  script_sha256=digest(Path(__file__)), samples_per_arc=361, sections=sections)
    check_pod_sections(cad, result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = probe(Path(__file__).resolve().parents[1]/'cad')
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
