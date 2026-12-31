"""Nested, overlapping metal leaves on the three existing nozzle mounts.

Dimensions below are appearance studies in mm. The mounting plane is local
z=0. The outlet faces +z, a leaf points along +x and its width runs along y.
"""
import math

import FreeCAD as App
import Part

V = App.Vector
Z = V(0, 0, 1)


def placed(shape, frame, angle=0):
    result = shape.copy()
    turn = App.Placement(V(), App.Rotation(Z, angle))
    result.Placement = frame.multiply(turn).multiply(shape.Placement)
    return result


def sheet(start, end, width0, width1, radius, thickness, corner, bevel, offset=0):
    """Taper a stamped plate on a sloping plane, rounding its corners and borders."""
    def point(z, y):
        return V(radius(z), offset+y, z)

    loop = [point(z, y) for z, w in ((start, width0), (end, width1))
            for y in ((-w, w) if z == start else (w, -w))]
    plate = Part.Face(Part.makePolygon(loop + loop[:1])).extrude(V(thickness, 0, 0))
    ends = [e for e in plate.Edges if e.BoundBox.ZLength < .00001 and e.BoundBox.YLength < .00001]
    plate = plate.makeFillet(corner, ends)
    # The single tangent chain follows all four corners of the top face.
    top = max(plate.Edges, key=lambda e: e.CenterOfMass.x-radius(e.CenterOfMass.z)
              if e.BoundBox.ZLength > .5*(end-start) else -1)
    return plate.makeFillet(bevel, [top])


def annulus(section, arc=360):
    points = [V(r, 0, z) for r, z in section]
    return Part.Face(Part.makePolygon(points + points[:1])).revolve(V(), Z, arc)


def interleaf(radius, length, pitch, scale, setback):
    """An independent inner shutter bridges each gap but stops behind the hem."""
    stop = length - setback*scale
    width = pitch*.815
    section = [(radius(z)+dr*scale, z) for z, dr in
               ((0, -2.93), (stop, -2.93), (stop, -4.65), (0, -4.65))]
    shutter = annulus(section, width)
    tips = [e for e in shutter.Edges if e.BoundBox.ZMin > stop-.001 and e.Length < 2*scale]
    shutter = shutter.makeFillet(1.1*scale, tips)
    outer = max((e for e in shutter.Edges if e.BoundBox.ZMin > stop-.001),
                key=lambda e: e.Length)
    shutter = shutter.makeFillet(.38*scale, [outer])
    shutter.rotate(V(), Z, (pitch-width)/2)
    return shutter


def hinge(center, half, height, pitch):
    """A rounded knuckle seated on the annular shoulder, with a small joint gap."""
    a, b = center-half, center+half
    arc = pitch-.85
    body = annulus([(a, 0), (b, 0), (b, height), (a, height)], arc)
    top = [e for e in body.Edges if e.BoundBox.ZMin > height-.001]
    body = body.makeFillet(half*.93, top)
    body.rotate(V(), Z, -arc/2)
    return body


def profile_at(params, angle):
    """Sample the symmetric lip profile at the actual azimuth of each leaf."""
    base, tip = params["blade_radii_mm"]
    length = params["length_mm"]
    setback = params["inner_setback_mm"]
    if angle is not None:
        a = math.radians(angle)
        s, c = math.sin(a), math.cos(2*a)

        def change(key):
            first, second, third = params[key]
            return first*s + second*c + third*math.sin(3*a)

        length += change("length_profile_mm")
        tip += change("radius_profile_mm")
        relief, oval = params["setback_profile_mm"]
        setback += oval*c - relief*(1+s)/2

    def radius(z):
        return base+(tip-base)*z/length

    return radius, length, setback


def metalwork(params, count, scale, angle=None):
    """Create one outer leaf, its staggered backing leaf and the narrow raised guides."""
    wide, narrow = params["half_widths_mm"]
    pitch = 360/count
    radius, length, _ = profile_at(params, angle)
    inner_r, inner_length, setback = profile_at(params, None if angle is None else angle+pitch/2)

    def layer(lift):
        return lambda z: radius(z)+lift*scale

    blade = sheet(0, length, wide, narrow, layer(-2), 2*scale, 1.45*scale, .46*scale)
    inner = interleaf(inner_r, inner_length, pitch, scale, setback)
    # Both guide rails flank the centre pull. All three are real rounded solids.
    lift = .34 if count == 12 else 0
    guides = [sheet(4.5*scale, length-4*scale, .72*scale, .82*scale, layer(lift),
                    1.74*scale, .57*scale, .47*scale, side*2.87*scale) for side in (-1, 1)]
    pull = sheet(1.5*scale, .525*length, 1.61*scale, 1.29*scale, layer(lift),
                 4.8*scale, .8*scale, .48*scale)
    if count != 12:
        return Part.makeCompound([blade, inner]), pull, *guides
    strips = []
    for side in (-1, 1):
        # A short return stripe sits inboard of the rounded edges.
        strips.append(sheet(3.8*scale, length-2.45*scale, .42*scale, .42*scale, radius,
                            .57*scale, .35*scale, .25*scale, side*(narrow-1.15*scale)))
    insert = sheet(1, length-3, 5.1, 4.24, radius, lift, 1.08, .13)
    hem = sheet(length-1.57, length-.56, narrow-1.2, narrow-1.35, radius, .4, .42, .18)
    return dict(blade=Part.makeCompound([blade, inner]), inset=insert, hem=hem,
                pull=pull, guides=guides, strips=strips)


def loft(wires):
    return Part.makeLoft(wires, True, False, False, 3)


def circle(center, radius, axis=Z):
    return Part.Wire([Part.makeCircle(radius, center, axis)])


def main_cowl(shell, params):
    """Join the actual cut section, then roll the bronze skin over the carrier."""
    z, y, radius = params["seat_z_mm"], params["center_y_mm"], params["cuff_radius_mm"]
    cut = 84.25
    shell = shell.cut(Part.makeBox(180, 180, 50, V(-90, -90, cut)))
    face, = [f for f in shell.Faces if f.BoundBox.ZMin > cut-.001]
    inside, = [w for w in face.Wires if not w.isSame(face.OuterWire)]

    def profile(first, rows):
        wires = [first]
        for level, offset, r in rows:
            wires.append(circle(V(0, offset, level), r))
        return loft(wires)

    dz = z - cut
    outside, inside_offset = params["rim_offsets_mm"]
    center = y+outside
    outer = profile(face.OuterWire, [(cut+dz*.32, .28*center, 56.3),
                                     (cut+dz*.7, center-.85, radius-.82), (z, center, radius)])
    bore = profile(inside, [(cut+dz*.35, .32*y, 50), (z-1, y-.72, 44.5), (z, y, 41.7)])
    shoulder = outer.cut(bore)
    # The two circles of the return are eccentric. Keep both edges tangent to the face.
    lip = params["lip_inner_mm"]
    roll = params["roll_mm"]
    if radius - lip - abs(outside-inside_offset) <= 2*roll:
        raise ValueError("Insufficient wall for the rolled edge")
    cap = Part.makeCylinder(radius, roll, V(0, center, z))
    cap = cap.cut(Part.makeCylinder(lip, roll, V(0, y+inside_offset, z)))
    rim = cap.makeFillet(roll-.05, [e for e in cap.Edges if e.BoundBox.ZMin > z+roll-.01])
    return shell, shoulder.fuse(rim).removeSplitter()


def throat(length):
    """Recess the illustrative cone behind the opening and keep the central void."""
    gasket = annulus([(42.3, .4), (40.55, .4), (40.55, -1.4), (41.4, -1.4), (41.4, 0), (42.3, 0)])
    sleeve = annulus([(40.55, 0), (35.65, length), (34.15, length), (38.45, 0),
                      (38.45, -1.6), (40.55, -1.6)])
    cone = annulus([(38.45, -3.5), (38.45, -.9), (37.8, -.9), (7.4, -12.5),
                    (7.4, -14.5), (38.1, -3.5)])
    cap = Part.makeSphere(7.4, V(0, 0, -12.5), Z, 0, 90)
    cap = cap.fuse(Part.makeCylinder(7.4, 2, V(0, 0, -14.5))).removeSplitter()
    return dict(BassSpeakerGasket=gasket, BassInnerThroat=sleeve,
                BassVisualCone=cone, BassDustCap=cap)


def set_part(doc, name, shape, changed):
    obj = doc.getObject(name)
    if not obj or not shape.Solids or not shape.isClosed() or not shape.isValid():
        raise ValueError(f"Missing or invalid nozzle part {name}")
    obj.Shape = shape
    changed.add(name)


def rear(doc, params, changed):
    axis = doc.BassNozzleShell.Placement
    source = doc.BassNozzleShell.Shape.copy()
    source.Placement = App.Placement()
    shell, cuff = main_cowl(source, params)
    set_part(doc, "BassNozzleShell", placed(shell, axis), changed)
    cuff = placed(cuff, axis)
    for part in (doc.RearStructuralFrame, doc.RearRecessLiner, doc.RearServicePanel):
        cuff = cuff.cut(part.Shape)
    set_part(doc, "BassNozzleRolledLip", cuff, changed)
    origin = V(0, params["center_y_mm"], params["seat_z_mm"])
    seat = axis.multiply(App.Placement(origin, App.Rotation()))
    for name, shape in throat(params["sleeve_length_mm"]).items():
        set_part(doc, name, placed(shape, seat), changed)
    edge = params["lip_inner_mm"] - abs(params["rim_offsets_mm"][1]) - .05
    ring = annulus([(49.65, 0), (edge, 0), (edge, 1.1), (49.65, 1.1)])
    set_part(doc, "BassNozzleMouthRing", placed(ring, seat), changed)
    joint = hinge((edge+49.65)/2, (edge-49.95)/2, 3.35, 30)
    joint.translate(V(0, 0, 1.1))
    for i in range(12):
        angle = params["clock_deg"] + i*30
        body = metalwork(params, 12, 1., angle)
        body["pull"] = body["pull"].cut(joint)
        names = {f"NozzlePetal{i}": body["blade"], f"NozzlePetalInset{i}": body["inset"],
                 f"NozzlePetalEndHem{i}": body["hem"], f"NozzlePetalRidge{i}": body["pull"],
                 f"NozzlePetalHinge{i}": joint}
        rails = [o.Name for o in doc.Objects if o.Name.startswith(f"NozzlePetalEdgeRail{i}_")]
        rails.sort(key=lambda n: int(n.split('_')[-1]))
        names.update(zip(rails, body["strips"], strict=True))
        names.update({f"NozzlePetalGuide{i}_{j}": shape for j, shape in enumerate(body["guides"])})
        for name, shape in names.items():
            set_part(doc, name, placed(shape, seat, angle), changed)


def pod_shell(root, params):
    """Blend the untouched inclined root into the new local rim, including a recessed seat."""
    r = params["cuff_radius_mm"]
    ra, rb = params.get("shoulder_radii_mm", (22.8, 25.1))
    ya, yb = params.get("shoulder_offsets_mm", (2.3, 2.8))
    taper = params.get("rim_taper_mm", 1.78)
    direction = root.Rotation.multVec(Z)

    def profile(r0, r1, r2, rows):
        def oval(center, radius, normal):
            h, shift = params["oval_offset_reduction_mm"]
            side = math.copysign(1, direction.x)
            x = normal.cross(V(0, -1, 0)).normalize()
            axis = normal.cross(x)
            ellipse = Part.Ellipse(center+x*(side*h)+axis*radius,
                                   center+x*(side*h-radius+shift), center+x*(side*h))
            edge = ellipse.toShape(-math.pi/2, math.pi*1.5)
            return Part.Wire([edge])

        first = circle(root.Base, r0, direction)
        end = V(0, 0, -1.5)
        second = oval(root.Base*.72+end*.28+V(0, ya, 0), r1, (direction*2+Z).normalize())
        third = oval(root.Base*.43+end*.57+V(0, yb, 0), r2, (direction+Z*2).normalize())
        return loft([first, second, third]+[circle(V(0, 0, z), radius) for z, radius in rows])

    outer = profile(19.4, ra, rb, [(-7.3, r-taper), (-2.3, r),
                                    (-.87, r-.39), (-.24, r-1.04), (0, r-1.98)])
    bore = profile(15, 18.8, 20.7, [(-11, 19.0), (-8, 18.1)])
    aperture = Part.makeCylinder(19.3, 8, V(0, 0, -8))
    return outer.cut(bore.fuse(aperture))


def tube_shell(root, sections):
    """Loft through the inclined clamp into the plane of the existing metalwork."""
    direction = root.Rotation.multVec(Z)

    def skin(radius, rows):
        profiles = [circle(root.Base, radius, direction)]
        for x, y, z, r, weight in rows:
            normal = (direction*weight + Z*(1-weight)).normalize()
            profiles.append(circle(V(x, y, z), r, normal))
        return loft(profiles)

    outer = skin(19.4, sections)
    bore = skin(15, [(4, 1, -26, 17, .62), (1.5, 0, -16, 18.3, .3),
                     (0, 0, -10, 18.5, 0), (0, 0, -8, 18, 0)])
    return outer.cut(bore.fuse(Part.makeCylinder(19.3, 8, V(0, 0, -8))))


def pod_cheek(params):
    """Rounded side plate with a slotted relief boss, not a working pivot."""
    x, y, z = params["boss_xyz_mm"]
    plate = Part.makeBox(24, -19.7-y, 22, V(x-12, y, -32))
    plate = plate.makeFillet(5, [e for e in plate.Edges if e.BoundBox.YLength > 1])
    plate = plate.makeFillet(1.2, [e for e in plate.Edges if e.BoundBox.YMax < y+.01])
    head = Part.makeCylinder(6.25, 2.8, V(x, y, z), V(0, -1, 0))
    head = head.makeFillet(.8, [e for e in head.Edges if e.BoundBox.YMax < y-2.7])
    slot = Part.makeBox(1.35, 2, 14, V(-.675, -1, -7))
    slot.rotate(V(), V(0, 1, 0), params["slot_deg"])
    slot.translate(V(x, y-2.8, z))
    plate = plate.fuse(head.cut(slot))
    plate.rotate(V(x, y, z), Z, params["angle_deg"])
    return plate


def lower_housings(doc, params, seat, changed, additions):
    """Fit the right housing once, then reflect the actual trimmed solids."""
    from drone_front import add_feature

    root = seat.inverse().multiply(doc.LowerPod_001.Placement)
    if "oval_sections" in params:
        body = placed(pod_shell(root, params), seat)
    else:
        body = placed(tube_shell(root, params["tube_sections_xyz_radius_root_weight"]), seat)
    cheek = placed(pod_cheek(params["cheek"]), seat)
    for obstacle in (doc.MainEnclosureShell, doc.BottomChassis, doc.ClosedBellyPan,
                     doc.SideFrontSpineRight, doc.LowerPodClamp_001):
        body = body.cut(obstacle.Shape)
        cheek = cheek.cut(obstacle.Shape)
    # Remove only enclosed cutoffs at the root. The cheek seats in its own pocket.
    cheek = max(cheek.Solids, key=lambda solid: solid.Volume)
    body = max(body.cut(cheek).Solids, key=lambda solid: solid.Volume)
    for code, side in (("001", "右"), ("1", "左")):
        if code == "1":
            body = body.mirror(V(), V(1, 0, 0))
            cheek = cheek.mirror(V(), V(1, 0, 0))
        set_part(doc, "LowerPod_"+code, body, changed)
        key = "LowerPodCheek_"+code
        add_feature(doc, key, "底部小喷管侧夹板 — "+side+"侧", cheek,
                    doc.getObject("LowerPodClamp_"+code), additions)
        changed.add(key)


def lower(doc, params, changed, additions):
    """Mirror about the machine centre, retaining the original two clamp planes."""
    leaves = metalwork(params, 14, .46)
    ring = annulus([(23, 0), (25.15, 0), (25.15, 1.55), (23, 1.55)])
    ring = ring.makeFillet(1.02, [e for e in ring.Edges if e.BoundBox.ZMin > 1.54])
    leaves = (leaves[0], leaves[1].cut(ring), leaves[2], leaves[3])
    disc = annulus([(0, -8), (19.3, -8), (19.3, 0), (18.3, 0), (18.3, -6), (0, -6)])
    x, y, z = params["rim_xyz_mm"]
    tilt, rake = params["tilt_rake_deg"]
    for side, code in ((-1, "1"), (1, "001")):
        rotation = App.Rotation(V(1, 0, 0), 180-rake).multiply(App.Rotation(V(0, 1, 0), side*tilt))
        seat = App.Placement(V(side*x, y, z), rotation)
        if "cheek" in params:
            if side > 0:
                lower_housings(doc, params, seat, changed, additions)
        else:
            start = doc.getObject("LowerPod_"+code).Placement
            shell = pod_shell(seat.inverse().multiply(start), params)
            shell = placed(shell, seat)
            for obstacle in ("MainEnclosureShell", "BottomChassis", "ClosedBellyPan",
                             "SideFrontSpine" + ("Left" if side < 0 else "Right"), "LowerPodClamp_"+code):
                shell = shell.cut(doc.getObject(obstacle).Shape)
            # The enclosed, disconnected root offcuts are not part of the cowl.
            shell = max(shell.Solids, key=lambda solid: solid.Volume)
            set_part(doc, "LowerPod_"+code, shell, changed)
        for stem, part in (("LowerPodRim", ring), ("LowerPodDiaphragm", disc)):
            set_part(doc, stem+"_"+code, placed(part, seat), changed)
        for i in range(14):
            suffix = str(i) if side < 0 else f"{i+1:03d}"
            a, b = ("2", "17") if side < 0 else ("001", "002")
            keys = ["LowerPodRib_1_"+suffix, "LowerPodPetalRidge_1_"+suffix,
                    f"LowerPodEdgeRail_1_{i}_{a}", f"LowerPodEdgeRail_1_{i}_{b}"]
            angle = params["clock_deg"] + i*360/14
            if side < 0:
                angle = 180-angle
            for key, part in zip(keys, leaves, strict=True):
                set_part(doc, key, placed(part, seat, angle), changed)
