"""Parametric fairings and terminal metalwork in the saved pod coordinate frames."""
import FreeCAD as App
import Part

import math

V = App.Vector


def pod_cowl(stations, root):
    """Loft the outer skin and a through bore from axial stations in mm."""
    def volume(layer):
        circles = []
        for index, row in enumerate(stations):
            circle = Part.Wire([Part.makeCircle(row[layer], V(0, row[3], row[0]))])
            if index == 0:
                circle.Placement = root
            circles.append(circle)
        return Part.makeLoft(circles, True, False)

    return volume(1).cut(volume(2))


def point(z, radius, angle):
    """Polar point on a plane normal to the local axis."""
    radians = math.radians(angle)
    return V(radius*math.cos(radians), radius*math.sin(radians), z)


def petal_wire(z, r_outer, r_inner, half_angle):
    """Closed circular sector with concentric edges."""
    a, b = half_angle, -half_angle
    outer = [point(z, r_outer, t) for t in (b, 0, a)]
    inner = [point(z, r_inner, t) for t in (a, 0, b)]
    return Part.Wire([Part.Arc(*outer).toShape(), Part.makeLine(outer[-1], inner[0]),
                      Part.Arc(*inner).toShape(), Part.makeLine(inner[-1], outer[0])])


def pod_metalwork(params):
    """One recessed blade, central raised rib and two swept rolled edges."""
    top, r = params["tip_z_mm"], params["tip_radius_mm"]
    width = params["leaf_half_angle_deg"]
    # The ring and the strain-relieving root retain their original stations.
    def radius(z):
        u = (z-37)/(top-37)
        return 26.55 + (r-26.55)*(.65*u+.35*u*u)

    def strip(levels, outer, inner, span):
        return Part.makeLoft([petal_wire(z, radius(z)+outer, radius(z)+inner, span)
                              for z in levels], True, False)

    def edge(angle):
        levels = (36.35, 40, 45, top-1.1)
        path = Part.BSplineCurve()
        path.interpolate([point(z, radius(z), angle) for z in levels])
        rail = Part.Wire(path.toShape())
        tangent = path.tangent(path.FirstParameter)[0]
        profile = Part.makeCircle(.38, point(levels[0], radius(levels[0]), angle), tangent)
        return rail.makePipeShell([Part.Wire([profile])], True, False)

    skin = strip([30, 36.8, 42, top], 0, -2.45, width)
    groove = strip([37.4, 43, top-1.6], .9, -.68, width-3.1)
    rib = strip([38.5, 43, top-2.9], .24, -.85, 1.35)
    return skin.cut(groove), rib, edge(-width+.8), edge(width-.8)


def fit_lower_pods(doc, params, changes):
    """Keep all fourteen leaves per pod, all native names and independent colours."""
    blade, ridge, edge_a, edge_b = pod_metalwork(params)
    disc = Part.makeCylinder(params["disc_radius_mm"], 2, V(0, 0, 42))
    dx, dy, dz = params["offset_out_y_z_mm"]
    ax, ay = params["angles_xy_deg"]
    for side, code in ((-1, "1"), (1, "001")):
        start = doc.getObject("LowerPod_"+code).Placement
        angle = App.Rotation(0, side*ay, ax)
        mount = App.Placement(start.Base + V(side*dx, dy, dz), angle.multiply(start.Rotation))

        def update(name, src, rotation=0):
            layer = App.Placement(V(), App.Rotation(V(0, 0, 1), rotation))
            shape = src.copy()
            shape.Placement = mount.multiply(layer).multiply(shape.Placement)
            doc.getObject(name).Shape = shape
            changes.add(name)

        root = mount.inverse().multiply(start)
        update("LowerPod_"+code, pod_cowl(params["cowl_z_outer_inner_y_mm"], root))
        update("LowerPodDiaphragm_"+code, disc)
        obj = doc.getObject("LowerPodRim_"+code)
        obj.Placement = mount
        changes.add(obj.Name)
        for i in range(14):
            angle = (2.2 if side < 0 else 177.8) + i*360/14
            suffix = str(i) if side < 0 else f"{i+1:03d}"
            rail_a, rail_b = ("2", "17") if side < 0 else ("001", "002")
            update("LowerPodRib_1_"+suffix, blade, angle)
            update("LowerPodPetalRidge_1_"+suffix, ridge, angle)
            update(f"LowerPodEdgeRail_1_{i}_{rail_a}", edge_a, angle)
            update(f"LowerPodEdgeRail_1_{i}_{rail_b}", edge_b, angle)
