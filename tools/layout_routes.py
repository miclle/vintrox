"""Tangent swept clearance bodies. The paths are design trials, not cable cut lists."""

from itertools import pairwise
from math import acos, atan2, cos, isclose, pi, sin, tan

import Part

from layout_geometry import EPS_LENGTH, WOOFER, Item, V, bounds, mm, valid

COLORS = {"data": "229db3", "dc": "e16c33", "speaker": "c75074", "signal": "b392de"}


def unit(v):
    if v.Length < EPS_LENGTH:
        raise ValueError("Coincident waypoints")
    return v / v.Length


def arc(a, mid, b):
    return Part.Arc(a, mid, b).toShape()


def centreline(points, radius):
    points = [V(*p) for p in points]
    direction = [unit(b-a) for a, b in pairwise(points)]
    edges = []
    last = points[0]
    for i, corner in enumerate(points[1:-1]):
        u, v = direction[i:i+2]
        angle = acos(max(-1, min(1, u.dot(v))))
        if not EPS_LENGTH < angle < pi-EPS_LENGTH:
            raise ValueError("Use one waypoint per turn")
        setback = radius * tan(angle/2)
        a, b = corner - u*setback, corner + v*setback
        if (a-last).dot(u) < EPS_LENGTH:
            raise ValueError(f"No tangent segment before {corner} at radius {radius}")
        normal = unit(v - u*u.dot(v))
        midpoint = a + u*(radius*sin(angle/2)) + normal*(radius*(1-cos(angle/2)))
        edges.extend([Part.makeLine(last, a), arc(a, midpoint, b)])
        last = b
    if (points[-1]-last).dot(direction[-1]) < EPS_LENGTH:
        raise ValueError("No final straight at this bend radius")
    edges.append(Part.makeLine(last, points[-1]))
    return Part.Wire(edges), direction[0]


def sweep(path, profile, area):
    shape = path.makePipeShell([profile], True, False)
    if len(shape.Solids) != 1 or not isclose(shape.Volume, path.Length*area, rel_tol=1e-5):
        raise ValueError("Sweep changed cross section or folded onto itself")
    return shape


def ribbon(p, flex):
    # Two mirrored arcs give a parallel exit and entry without twisting the ribbon.
    x, y, _ = p["origin"]
    _, f, _, x0, b, _ = bounds(flex)
    z = p["trial_ribbon_z"]
    start, end = V(x0, (f+b)/2, z), V(x, y+p["estimated_y"]/2, z)
    width, thick = p["trial_ribbon_width_thickness"]
    lead, tail = p["trial_ribbon_straight_ends"]
    a, c = start + V(lead, 0, 0), end - V(tail, 0, 0)
    dx, dy = c.x-a.x, c.y-a.y
    if dx <= 0 or dy <= 0:
        raise ValueError("Re-evaluate the flat-flex orientation")
    r = (dx**2 + dy**2)/(4*dy)
    theta = 2*atan2(dy, dx)
    delta = V(r*sin(theta/2), r*(1-cos(theta/2)), 0)
    middle = (a+c)/2
    wire = Part.Wire([Part.makeLine(start, a), arc(a, a+delta, middle),
                      arc(middle, c-delta, c), Part.makeLine(c, end)])
    profile = Part.makePolygon([start+V(0, t*thick/2, w*width/2)
                                for t, w in ((1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1))])
    return sweep(wire, profile, width*thick), wire.Length, r, start, end


def bass_lead(items):
    rear = items[WOOFER].shape
    surface, = [f.Surface for f in rear.Faces if isinstance(f.Surface, Part.Cylinder)]
    end = surface.Center
    turn = end - surface.Axis*30
    start = V(turn.x, turn.y, bounds(items["BassAmp"].shape)[2])
    return ["低音单元独立双线", "speaker", "BassAmp", WOOFER, 3, 8,
            [list(v) for v in (start, turn, end)]]


def routing(params, driver, items):
    if params["units"] != "mm":
        raise ValueError("Expected route dimensions in mm")
    cables, report = {}, {}

    def add(name, shape, title, color, start_obj, end_obj, a, b, length, radius):
        valid(name, shape)
        for obj, point in ((start_obj, a), (end_obj, b)):
            endpoint = Part.Vertex(point)
            if endpoint.distToShape(items[obj].shape)[0] > EPS_LENGTH:
                raise ValueError(f"Route {name} does not meet {obj}. Revisit its waypoints.")
        cables[name] = Item(f"{title} · 路径", shape, "wires", color, "trial")
        report[name] = {"between": [start_obj, end_obj], "centreline_mm": mm(length),
                        "bend_radius_mm": mm(radius) if radius else None,
                        "endpoints_xyz": [[mm(v) for v in point] for point in (a, b)]}

    band, length, radius, a, b = ribbon(driver, items["BackFlex"].shape)
    add("FlexLink", band, "屏幕排线", "e1ad42", "BackFlex", "DriverTop", a, b, length, radius)
    for name, values in {**params["routes"], "WooferPair": bass_lead(items)}.items():
        title, family, first, last, diameter, radius, xyz = values
        if diameter <= 0 or (len(xyz) > 2 and radius <= diameter/2):
            raise ValueError(f"Invalid radius on {name}")
        path, tangent = centreline(xyz, radius)
        start, end = V(*xyz[0]), V(*xyz[-1])
        section = Part.Wire(Part.makeCircle(diameter/2, start, tangent))
        shape = sweep(path, section, pi*(diameter/2)**2)
        add(name, shape, title, COLORS[family], first, last, start, end, path.Length, radius)
    return cables, report
