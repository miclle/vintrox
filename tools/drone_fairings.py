"""Parametric fairings, nozzle metalwork and swept external cables."""
import FreeCAD as App
import Part

import math

V = App.Vector


def round_sweep(stations, degree):
    """Loft circular profiles normal to the centre line with a continuous seam."""
    path = [V(*row[:3]) for row in stations]
    seam = V(1, 0, 0)
    wires = []
    for i, (center, row) in enumerate(zip(path, stations)):
        direction = V(0, 0, 0)
        if i:
            direction = direction + (center-path[i-1]).normalize()
        if i+1 < len(path):
            direction = direction + (path[i+1]-center).normalize()
        direction.normalize()
        seam = seam - direction*seam.dot(direction)
        seam.normalize()
        circle = Part.Circle(center, direction, row[3])
        circle.XAxis = seam
        wires.append(Part.Wire([circle.toShape()]))
    return Part.makeLoft(wires, True, False, False, degree)


def fit_sweeps(doc, profiles, changes):
    """Keep each original root and expose all three solid sweeps to inspection."""
    roots = {'Antenna': [(0, 243.86088, 236)],
             'UnderbodyLoop0': [(-44.5, 72.8, 57), (-44.5, 126.6, 57)],
             'UnderbodyLoop1': [(44.5, 72.8, 57), (44.5, 126.6, 57)]}
    if profiles.keys() != roots.keys():
        raise ValueError('Expected the antenna and both return loops')
    for name, ends in roots.items():
        rows = profiles[name]['stations_xyz_radius_mm']
        if any((V(*row[:3])-V(*point)).Length > .001
               for row, point in zip((rows[0], rows[-1]), ends)):
            raise ValueError('Changed cable mounting point in '+name)
        doc.getObject(name).Shape = round_sweep(rows, profiles[name]['max_degree'])
        changes.add(name)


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


def nozzle_cuff(params):
    """Roll a smooth oval return between the fairing and the offset steel throat."""
    x, y = params["outer_radii_mm"]
    cy, z = params["offset_y_mm"], params["end_z_mm"]

    def volume(rows):
        wires = [Part.Wire([Part.Ellipse(V(0, center, level), a, b).toShape()])
                 for level, a, b, center in rows]
        return Part.makeLoft(wires, True, False, False, 3)

    outside = volume([(84.4, 55.92, 55.1, .2), (86.2, 57, 56.5, 1.4),
                      (89.8, x-.45, y-.45, cy-.75), (z-1.9, x, y, cy),
                      (z-.65, x-.55, y-.55, cy), (z, x-1.55, y-1.55, cy)])
    bore = volume([(83, 53.3, 52.2, 1), (86, 51.6, 51.4, 3.8), (90, 50.3, 50.2, 6.8),
                   (z-.7, 50.9, 50.8, 7.15), (z+.2, 51.8, 51.7, 6.8),
                   (z+1, 52.5, 52.3, 6.6)])
    return outside.cut(bore)


def fit_rear_nozzle(doc, params, changes):
    """Keep the mouth open and expose the cream backing through the red triangle."""
    obj = doc.BassNozzleRolledLip
    cuff = nozzle_cuff(params)
    cuff.Placement = obj.Placement.multiply(cuff.Placement)
    obj.Shape = cuff
    changes.add(obj.Name)
    cut_warning_mark(doc, changes)


def cut_warning_mark(doc, changes):
    """Reveal the existing cream backing independently of the chosen nozzle."""
    obj = doc.BassWarningTriangleInset
    local = obj.Shape.copy()
    pose = local.Placement
    local.Placement = App.Placement()
    stem = [V(x, -70, z) for x, z in [(-1.4, 41), (1.7, 41), (1.05, 50),
                                      (-.75, 50), (-1.4, 41)]]
    slot = Part.Face(Part.makePolygon(stem)).extrude(V(0, 22, 0))
    dot = Part.makeCylinder(1.5, 22, V(.15, -70, 53.3), V(0, 1, 0))
    mask = local.cut(slot).cut(dot)
    if len(mask.Faces) <= len(local.Faces) or mask.Volume >= local.Volume:
        raise ValueError("Missing warning mark in the saved geometry")
    mask.Placement = pose.multiply(mask.Placement)
    obj.Shape = mask
    obj.addProperty("App::PropertyBool", "AlertAperture", "Appearance")
    obj.AlertAperture = True
    changes.add(obj.Name)


def fit_rear_panel(doc, values, changes):
    """Narrow both flares about the rear jamb and turn the lower plate corners."""
    scale = values['cheek_width_scale']
    for side, sign in [('Left', -1), ('Right', 1)]:
        cheek = doc.getObject('RearArmourCheek'+side)
        origin = sign*89
        mat = App.Matrix()
        mat.A11 = scale
        mat.A14 = origin*(1-scale)
        cheek.Shape = cheek.Shape.transformGeometry(mat)
        changes.add(cheek.Name)
    plate = doc.RearLowerSlope.Shape.copy()
    ends = [e for e in plate.Edges if e.BoundBox.YMax < 150.001
            and e.BoundBox.ZMax < 61.81 and abs(e.CenterOfMass.x) > 100.79]
    if len(ends) != 2:
        raise ValueError('Could not identify both lower corners')
    doc.RearLowerSlope.Shape = plate.makeFillet(values['plate_radius_mm'], ends)
    changes.add('RearLowerSlope')
