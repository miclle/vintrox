"""FreeCAD details around the measured flat panel and left accessory."""
import math

import FreeCAD as App
import Part

V = App.Vector


def rounded_block(width, height, radius, front, depth):
    """Round the four edges along Y and leave both XZ faces flat."""
    block = Part.makeBox(width, depth, height, V(-width/2, front, 149-height/2))
    return block.makeFillet(radius, [e for e in block.Edges if e.BoundBox.YLength > depth/2])


def screen_trim(doc, settings, changed):
    """Retain the panel, display, cover, aperture and outer perimeter."""
    bezel = doc.ScreenBezel.Shape.copy()
    face = next(f for f in bezel.Faces if f.BoundBox.YMax < -12.999 and len(f.Wires) == 2)
    opening = min(face.Wires, key=lambda wire: wire.BoundBox.XLength)
    doc.ScreenBezel.Shape = bezel.makeFillet(settings['return_radius_mm'], opening.Edges)

    band = settings['trim_width_mm']
    rim = rounded_block(224.2, 176.2, 13, -15, 3)
    bore = rounded_block(224.2-2*band, 176.2-2*band, 13-band, -16, 5)
    ring = rim.cut(bore)
    doc.BezelLip.Shape = ring.makeFillet(settings['trim_roll_mm'],
                                         [e for e in ring.Edges if e.BoundBox.YLength < 1e-5])
    changed.update(('ScreenBezel', 'BezelLip'))


def shoulder_screws(doc, settings, changed):
    """Cut a round-ended horizontal slot into each raised shoulder screw."""
    radius = settings['bolt_radius_mm']
    for side, sign in (('Left', -1), ('Right', 1)):
        obj = doc.getObject('HoodShoulderBolt'+side)
        center = obj.Shape.optimalBoundingBox(False, False).Center
        y, z = center.y, center.z
        base = V(sign*124.6, y, z)
        axis = V(sign, 0, 0)
        head = Part.makeCylinder(radius, 3.55, base, axis)
        front = [e for e in head.Edges if abs(e.CenterOfMass.x) > 128]
        head = head.makeFillet(1.12, front)
        slot = Part.makeBox(7, 7.8, 2.05, V(123 if sign > 0 else -130, y-3.9, z-1.025))
        slot = slot.makeFillet(1.0, [e for e in slot.Edges if e.BoundBox.XLength > 6])
        obj.Shape = head.cut(slot)
        changed.add(obj.Name)


def cap_length(doc, ratio):
    """Resize the nose and ribs at the collar, retaining the lens and LED sizes."""
    local = doc.UtilityBarrelLeft.Placement.toMatrix()
    stretch = App.Matrix()
    stretch.A22 = ratio
    stretch.A24 = 90*(1-ratio)
    transform = local.multiply(stretch).multiply(local.inverse())
    for obj in doc.Objects:
        if obj.Name.startswith('UtilityCap'):
            obj.Shape = obj.Shape.transformGeometry(transform)
        elif obj.Name.startswith(('UtilityIndicator', 'UtilityFrontLens', 'UtilityLED')):
            reach = 17.2 if obj.Name.startswith('UtilityLED') else 19
            shift = doc.UtilityBarrelLeft.Placement.Rotation.multVec(V(0, reach*(1-ratio), 0))
            obj.Placement = App.Placement(shift, App.Rotation()).multiply(obj.Placement)


def legend_shapes(angle, details=None):
    """A tangential plate and six raised ink shapes. Read along -Y from the left."""
    theta = math.radians(angle)
    normal = V(math.sin(theta), 0, math.cos(theta))
    up = V(math.cos(theta), 0, -math.sin(theta))
    right = V(0, -1, 0)
    origin = V(-132, 117 if details else 115, 77)
    height = details['plate_height_mm']/2 if details else 1.
    length = details['plate_length_mm']/2 if details else 14.2
    scale = details['glyph_scale'] if details else 1.

    def point(u, v, h):
        return origin + u*right + v*up + h*normal

    def face(coords, h):
        return Part.Face(Part.makePolygon([point(u, v, h) for u, v in coords+[coords[0]]]))

    strip = face([(-length, -height), (length, -height), (length, height), (-length, height)], 20.87)
    plate = strip.extrude(.54*normal)
    plate = plate.makeFillet(.48, [e for e in plate.Edges if abs(e.Length-.54) < 1e-5])
    glyphs = {
        'N': [(0, 0), (.33, 0), (.33, 1.09), (1.18, 0), (1.54, 0),
              (1.54, 1.62), (1.21, 1.62), (1.21, .53), (.36, 1.62), (0, 1.62)],
        'F': [(0, 0), (.34, 0), (.34, .62), (1.21, .62), (1.21, .94), (.34, .94),
              (.34, 1.29), (1.45, 1.29), (1.45, 1.62), (0, 1.62)],
        '-': [(0, .65), (4.6, .65), (4.6, .97), (0, .97)],
    }
    letters = []
    starts = (-12.78, -8.60, -2.3, 4.6, 8.40, 11.80) if details else (-10, -7.85, -2.6, 5.1, 7.26, 9.13)
    for char, x in zip('ON-OFF', starts):
        if char == 'O':
            center = point(x+.86*scale, 0, 21.41)
            outer = Part.makeCylinder(.815*scale, .125, center, normal)
            inner = Part.makeCylinder(.48*scale, .32, center-.1*normal, normal)
            letters.append(outer.cut(inner))
        else:
            sx = 1. if char == '-' else scale
            outline = face([(sx*u+x, scale*(v-.81)) for u, v in glyphs[char]], 21.41)
            letters.append(outline.extrude(.125*normal))
    return plate, Part.makeCompound(letters)


def switch_legend(doc, angle, details=None):
    """Reuse two saved colours. No font, texture or renderer overlay is required."""
    plate, letters = legend_shapes(angle, details)
    additions = {}
    for key, label, shape, source in (
        ('UtilitySwitchPlateLeft', '左侧外挂筒开关铭牌', plate, doc.CheekUtilityLabelRight),
        ('UtilitySwitchTextLeft', '左侧外挂筒开关标字', letters, doc.UtilityLegendRight),
    ):
        shape.Placement = doc.UtilityBarrelLeft.Placement.multiply(shape.Placement)
        add_feature(doc, key, label, shape, source, additions)
    return additions


def slotted_louver(sign, z, thickness, radius):
    """Round only the outer edges of the ten apertures, retaining the backing."""
    x = 114.85 if sign == 1 else -114.85-thickness
    cover = Part.makeBox(thickness, 44.2, 4.256, V(x, -11.98, z-2.128))
    slot = Part.makeBox(thickness+2, 42.12, 2.48, V(x-1, -10.94, z-1.24))
    slot = slot.makeFillet(1.225, [e for e in slot.Edges if e.BoundBox.XLength > thickness+1])
    cover = cover.cut(slot)
    face = max(cover.Faces, key=lambda f: sign*f.CenterOfMass.x)
    inside = min(face.Wires, key=lambda w: w.BoundBox.ZLength)
    return cover.makeFillet(radius, inside.Edges)


def speaker_neck(sign, cuts):
    """Leave full diameter at the root and wing mounting face."""
    axis = V(sign, 0, 0)
    base = V(107*sign, 126, 151)
    shank = Part.makeCylinder(27, 30, base, axis)
    grooves = []
    for j in range(cuts):
        angle = math.tau*j/cuts
        point = base+axis*9.2+V(0, 28.1*math.sin(angle), 28.1*math.cos(angle))
        grooves.append(Part.makeCylinder(3.35, 13.6, point, axis))
    grooved = shank.cut(Part.makeCompound(grooves))
    ring = Part.makeTorus(27, .64, base+axis*7.65, axis)
    return grooved.cut(ring)


def seat_neck(doc, side, sign, neck):
    """Open the root of the neck up to the original centre piece and cone."""
    center = doc.getObject('SpeakerCentre'+side).Shape
    cone = doc.getObject('SpeakerVisualCone'+side).Shape
    box = center.optimalBoundingBox(False, False)
    root = V(sign*106, box.Center.y, box.Center.z)
    reach = max(abs(box.XMax), abs(box.XMin)) - 106
    bore = Part.makeCylinder(box.YLength/2, reach, root, V(sign, 0, 0))
    seated = neck.cut(bore).cut(cone)
    if len(seated.Solids) != 1 or len(seated.Shells) != 1:
        raise ValueError('Expected a single open-backed hub')
    return seated.Solids[0]


def fit_side_detail(doc, values, changes):
    """Machine visible openings and the left pushbutton, keeping both controls."""
    for side, sign in [('Left', -1), ('Right', 1)]:
        for index in range(10):
            part = doc.getObject('CheekVentRib'+side+str(index))
            z = part.Shape.optimalBoundingBox(False, False).Center.z
            part.Shape = slotted_louver(sign, z, values['rib_depth_mm'], values['edge_radius_mm'])
            changes.add(part.Name)
        neck = doc.getObject('SpeakerHubNeck'+side)
        grooved = speaker_neck(sign, values['neck_grooves'])
        if values.get('recess_hub'):
            grooved = seat_neck(doc, side, sign, grooved)
        neck.Shape = grooved
        changes.add(neck.Name)
    button = doc.CheekButtonLeft.Shape.copy()
    rim = min(button.Edges, key=lambda edge: edge.CenterOfMass.x)
    doc.CheekButtonLeft.Shape = button.makeFillet(values['button_radius_mm'], [rim])
    changes.add('CheekButtonLeft')


def seat_arrow_pad(doc, settings):
    """Lower the red plunger into the original four-way dial and scale its four arrows."""
    dial = doc.CheekDialLeft.Shape
    box = dial.optimalBoundingBox(False, False)
    front = V(box.XMin, box.Center.y, box.Center.z)
    axis = V(-1, 0, 0)
    # The four channels in this dial share a planar floor. End the bore at that floor.
    base = max((f for f in dial.Faces if f.BoundBox.XLength < 1e-5
                and box.XMin+.1 < f.CenterOfMass.x < box.XMax-.1), key=lambda f: f.Area)
    depth = base.CenterOfMass.x-front.x
    center = front-axis*depth
    bore = Part.makeCylinder(settings['pad_bore_mm']/2, depth+1, center, axis)
    dial, = dial.cut(bore).Solids
    edges = [e for e in dial.Edges if e.BoundBox.XMax < front.x+.01]
    doc.CheekDialLeft.Shape = dial.makeFillet(.32, edges)
    button = Part.makeCylinder(settings['button_diameter_mm']/2, depth+settings['rise_mm'], center, axis)
    rim = [e for e in button.Edges if e.BoundBox.XMax < front.x]
    doc.CheekButtonLeft.Shape = button.makeFillet(.55, rim)
    for index in range(4):
        arrow = doc.getObject('CheekArrowLeft'+str(index))
        face = arrow.Shape.copy()
        mid = face.optimalBoundingBox(False, False).Center
        root = V(front.x, mid.y, mid.z)
        face.scale(settings['arrow_scale'], root)
        face.translate((root-front)*settings['arrow_outward_fraction'])
        arrow.Shape = face


def inset_grilles(doc, settings, changes):
    """Give each grille a supporting rim and seat. Keep all original ribs and backings."""
    # Use the common pad mounting plane, not the tolerance-expanded spline bounds.
    outer = -doc.CheekDialLeft.Shape.optimalBoundingBox(False, False).XMax
    width = settings['rim_depth_mm']
    shift = outer+settings['grille_rise_mm']-settings['rib_depth_mm']-114.85
    for side, sign in [('Left', -1), ('Right', 1)]:
        body = doc.getObject('FrontCheek'+side)
        back = doc.getObject('VentBacking'+side)
        for obj in [back]+[doc.getObject('CheekVentRib'+side+str(i)) for i in range(10)]:
            obj.Placement = App.Placement(V(sign*shift, 0, 0), App.Rotation()).multiply(obj.Placement)
            changes.add(obj.Name)
        box = back.Shape.optimalBoundingBox(False, False)
        foot = box.XMin if sign > 0 else box.XMax-5.4
        seat = Part.makeBox(5.4, box.YLength, box.ZLength, V(foot, box.YMin, box.ZMin))
        x = outer-width if sign > 0 else -outer
        if 'lower_return_mm' in settings:
            # The original side skins have different bottom levels. Continue each one.
            z = round(body.Shape.optimalBoundingBox(False, False).ZMin, 4)
            rim = Part.makeBox(width, 17.6, 190.52-z, V(x, -12.55, z))
            rim = rim.makeFillet(settings['lower_return_mm'], [e for e in rim.Edges
                                 if e.BoundBox.XLength > width-.01 and e.CenterOfMass.y < -12.4
                                 and e.CenterOfMass.z < z+.01])
            rim = rim.makeFillet(1.15, [e for e in rim.Edges if e.BoundBox.XLength > width-.01
                                       and e.CenterOfMass.y < -12.4 and e.CenterOfMass.z > 190])
        else:
            rim = Part.makeBox(width, 11.4, 102, V(x, -12.55, 84))
            rim = rim.makeFillet(2.4, [e for e in rim.Edges
                                      if e.BoundBox.XLength > width-.01 and e.CenterOfMass.y < -12.4])
        # Keeping the original spline boundaries avoids new invalid p-curves on the right.
        body.Shape, = body.Shape.fuse(rim).cut(seat).Solids
        changes.add(body.Name)


def shoulder_band(crown, sign, center, lean, width):
    """Use the two smooth spans of the original crown as the inner wall."""
    skin = max(crown.Faces, key=lambda f: f.Area).Surface
    guide = skin.vIso(-30.)
    for i, p in enumerate(guide.getPoles(), 1):
        y = center-width/2+(p.z-229.)*lean/16
        guide.setPole(i, V(p.x, y, p.z))

    def at(z):
        left, right = guide.FirstParameter, guide.LastParameter
        for _ in range(52):
            mid = (left+right)/2
            if guide.value(mid).z < z:
                left = mid
            else:
                right = mid
        return (left+right)/2

    edges = []
    shift = V(.25*sign, 0, 0)
    for bottom, top in ((221, 233), (233, 237)):
        curved = guide.copy()
        curved.segment(at(bottom), at(top))
        base = curved.toShape()
        front = base.copy()
        front.translate(shift)
        edges.extend([base, front])
    for z in (221, 237):
        end = guide.value(at(z))
        edges.append(Part.makeLine(end, end+shift))
    outline = Part.Wire(Part.sortEdges(edges)[0])
    return Part.Face(outline).extrude(V(0, width, 0))


def vented_spine(shape, sign, settings):
    """Keep the lower perforations and rebuild the turned top with three slots."""
    outer = max(shape.Faces, key=lambda f: f.Area+sign*f.CenterOfMass.x)
    x = outer.CenterOfMass.x
    # Retain the two tangent arcs at the ends of the old slotted top.
    edges = [e for e in outer.OuterWire.Edges if e.BoundBox.ZMin < 219
             or (isinstance(e.Curve, Part.Circle) and e.BoundBox.ZMin > 228)]
    ends = [v.Point for e in edges for v in e.Vertexes if v.Point.z > 231.5]
    if len(ends) != 2:
        raise ValueError('Missing tangent points on the spine')
    wire = Part.Wire(Part.sortEdges(edges+[Part.makeLine(*ends)])[0])
    face = Part.Face(wire)
    for hole in outer.Wires:
        if not hole.isSame(outer.OuterWire):
            face = face.cut(Part.Face(hole))
    thickness = shape.optimalBoundingBox(False, False).XLength
    flange = settings.get('return_mm', 0)
    plate = face.Faces[0].extrude(V(-sign*thickness, 0, 0))
    if flange:
        extension = face.Faces[0].extrude(V(-sign*(thickness+flange), 0, 0))
        inset = min(x, x-sign*(thickness+flange))-1
        lip = extension.common(Part.makeBox(thickness+flange+2, 70, 10, V(inset, 22, 230.5)))
        plate = plate.fuse(lip).removeSplitter()
        thickness += flange
    edge, = [e for e in plate.Edges if e.BoundBox.ZMin > 231.5 and e.Length > 38
             and e.CenterOfMass.x*sign > 108 and e.BoundBox.ZMax > 234]
    plate = plate.makeFillet(settings['corner_radius_mm'], [edge])
    width = settings['slot_width_mm']
    for y in settings['slot_centers_mm']:
        slot = Part.makeBox(thickness+2, width, 30, V(min(x, x-sign*thickness)-1,
                                                    y-width/2, settings['slot_floor_mm']))
        slot = slot.makeFillet(.61, [e for e in slot.Edges if e.BoundBox.XLength > 5])
        plate = plate.cut(slot)
    solid, = plate.Solids
    return solid


def shoulder_details(doc, settings, changed):
    for side, sign in [('Left', -1), ('Right', 1)]:
        crown = doc.getObject('HoodShoulderCrown'+side).Shape
        marks = sorted((o for o in doc.Objects if o.Name.startswith('HoodMark')
                        and sign*o.Shape.CenterOfMass.x > 0), key=lambda o: o.Shape.CenterOfMass.y)
        for obj, y in zip(marks, settings['stripe_y_mm'], strict=True):
            band = shoulder_band(crown, sign, y, settings['stripe_lean_mm'], settings['stripe_width_mm'])
            band = band.cut(doc.ProjectingBrow.Shape)
            if settings.get('return_mm'):
                band = band.cut(doc.getObject('HoodShoulderPlate'+side).Shape)
            solid, = band.Solids
            obj.Shape = solid
            changed.add(obj.Name)
        obj = doc.getObject('SideFrontSpine'+side)
        box = obj.Shape.optimalBoundingBox(False, False)
        spine = vented_spine(obj.Shape, sign, settings)
        if settings.get('fit_clamps'):
            # The outside fillet propagates along the tangent edge to the foot.
            # Leave the original clamp in place and form its seat on the spine.
            clamp = doc.LowerPodClamp_1 if sign == -1 else doc.LowerPodClamp_001
            spine, = spine.cut(clamp.Shape).Solids
        obj.Shape = spine
        back = doc.getObject('SideFrontSpineLiner'+side)
        x = box.XMin-.81 if sign == 1 else box.XMax
        back.Shape = Part.makeBox(.81, 39., 14.5 if settings.get('return_mm') else 14.3,
                                  V(x, 35.7, 216.))
        changed.update([obj.Name, back.Name])


def align_controls(doc, settings):
    """Move the two switches apart on the barrel, keeping both inset solids."""
    axis = V(0, 1, 0)
    center = V(-132, 0, 77)
    mount = doc.UtilityBarrelLeft.Placement

    def moved(shape, angle):
        local = shape.copy()
        local.Placement = mount.inverse().multiply(local.Placement)
        local.rotate(center, axis, angle)
        local.Placement = mount.multiply(local.Placement)
        return local

    bottom, top = settings['rocker_delta_deg'], settings['buttons_delta_deg']
    for key in ('UtilityControlLeft', 'UtilitySwitchLeft'):
        obj = doc.getObject(key)
        obj.Shape = moved(obj.Shape, bottom)
    obj = doc.UtilityControlInsetLeft
    insert, key = sorted(obj.Shape.Solids, key=lambda s: -s.Volume)
    obj.Shape = Part.makeCompound([moved(insert, bottom), moved(key, top)])
    red = doc.UtilitySwitchRedLeft
    red.Shape = moved(red.Shape, top)


def lamp_geometry(doc, settings, ratio):
    """Seat the lens and four separate indicator lights in the trimmed nose."""
    mount = doc.UtilityBarrelLeft.Placement
    center = V(-132, 90-19*ratio, 77)
    axis = V(0, 1, 0)
    cap = doc.UtilityCapLeft.Shape.copy()
    cap.Placement = mount.inverse().multiply(cap.Placement)
    lens = Part.makeCylinder(2.4, 2., center-2*axis, axis)
    lens = lens.makeFillet(.48, [e for e in lens.Edges if e.CenterOfMass.y < center.y-1.9])
    lens.Placement = mount.multiply(lens.Placement)
    doc.UtilityFrontLensLeft.Shape = lens
    lamps = []
    for x, z in settings['indicator_offsets_mm']:
        p = center + V(x, 0, z)
        points = cap.section(Part.makeLine(p-axis*4, p+axis*10)).Vertexes
        if len(points) != 1:
            raise ValueError('Expected a single nose surface under each lens')
        base = points[0].Point - axis*.70
        lamp = Part.makeCylinder(settings['indicator_radius_mm'], 1.63, base, axis)
        lamp = lamp.makeFillet(.36, [e for e in lamp.Edges if e.CenterOfMass.y < base.y+.02])
        cap = cap.cut(lamp)
        lamp.Placement = mount.multiply(lamp.Placement)
        lamps.append(lamp)
    if settings.get('stepped_controls'):
        for i in range(4):
            rib = doc.getObject('UtilityCapRibLeft'+str(i)).Shape.copy()
            rib.Placement = mount.inverse().multiply(rib.Placement)
            cap = cap.cut(rib)
    cap.Placement = mount.multiply(cap.Placement)
    doc.UtilityCapLeft.Shape, = cap.Solids
    return lamps


def trim_controls(doc):
    """Form seats on the round barrel without filling in the existing holes."""
    mount = doc.UtilityBarrelLeft.Placement
    barrel = Part.makeCylinder(21., 60, V(-132, 93, 77), V(0, 1, 0))
    barrel.Placement = mount.multiply(barrel.Placement)
    ring = doc.UtilityCollarLeft1.Shape
    button = doc.UtilitySwitchRedLeft
    slider = doc.UtilitySwitchLeft.Shape
    insert = doc.UtilityControlInsetLeft
    holder = doc.UtilityControlLeft
    plate = doc.UtilitySwitchPlateLeft
    plate.Shape, = plate.Shape.cut(barrel).Solids
    button.Shape, = button.Shape.cut(barrel).Solids
    holder.Shape, = holder.Shape.cut(insert.Shape).cut(ring).cut(barrel).Solids
    insert.Shape = insert.Shape.cut(slider).cut(barrel)


def accessory_details(doc, settings, ratio, additions):
    """Keep all three existing lights and add the fourth seen in still 01."""
    align_controls(doc, settings)
    if settings.get('stepped_controls'):
        pointer = recessed_switch(doc, settings)
        add_feature(doc, 'UtilitySwitchIndexLeft', '左侧外挂筒拨钮红标', pointer,
                    doc.UtilitySwitchRedLeft, additions)
        rounded_button(doc)
        indicator_ring(doc, ratio)
    trim_controls(doc)
    lamps = lamp_geometry(doc, settings, ratio)
    if len(lamps) != 4:
        raise ValueError('Expected four separate blue indicator lenses')
    for index in range(3):
        doc.getObject('UtilityLEDLeft'+str(index)).Shape = lamps[index]
    add_feature(doc, 'UtilityLEDLeft3', '外挂筒青色指示灯 — 左侧·04', lamps[3], doc.UtilityLEDLeft0, additions)


def add_feature(doc, key, label, shape, source, additions):
    obj = doc.addObject('Part::Feature', key)
    obj.Label = label
    obj.Shape = shape
    obj.addProperty('App::PropertyString', 'RenderMaterial', 'Appearance')
    obj.RenderMaterial = source.RenderMaterial
    obj.ViewObject.ShapeColor = tuple(source.ViewObject.ShapeColor[:3])
    obj.ViewObject.DisplayMode = 'Shaded'
    obj.ViewObject.Visibility = True
    additions[obj.Name] = (obj.Label, len(shape.Solids), list(obj.ViewObject.ShapeColor[:3]))


def recessed_switch(doc, settings):
    """Make the slider project past the yellow window, leaving a slot for its red index."""
    pivot = V(-132, 0, 77)

    def panel(u, y, z, width, length, depth, radius):
        shape = Part.makeBox(width, length, depth, pivot+V(u-width/2, y-length/2, z))
        return shape.makeFillet(radius, [e for e in shape.Edges if e.BoundBox.ZLength > depth*.9])

    def mounted(shape):
        shape.rotate(pivot, V(0, 1, 0), -63+settings['rocker_delta_deg'])
        shape.Placement = doc.UtilityBarrelLeft.Placement.multiply(shape.Placement)
        return shape

    slider = panel(0, 117.5, 21.68, 6.8, 13.66, 2.24, .88)
    slider = slider.makeFillet(.32, [e for e in slider.Edges if e.BoundBox.ZMin > 100.91])
    hollow = panel(0, 117.5, 23.22, 3.59, 10.85, 1.64, .71)
    slider, = slider.cut(hollow).Solids
    slider = slider.makeFillet(.18, [e for e in slider.Edges
                                     if e.BoundBox.ZMin > 100.91 and 111.9 < e.CenterOfMass.y < 123.1
                                     and abs(e.CenterOfMass.x+132) < 2.0])
    pointer = panel(0, 113.6, 23.22, 3.10, 1.37, .35, .41)
    pointer = pointer.makeFillet(.16, [e for e in pointer.Edges if e.BoundBox.ZMin > 100.56])
    doc.UtilitySwitchLeft.Shape = mounted(slider)
    return mounted(pointer)


def indicator_ring(doc, ratio):
    """Model concentric steps and three interrupted highlights around the red lamp."""
    center = V(-132, 90-19*ratio, 77)
    axis = V(0, -1, 0)

    def ring(outer, inner, start, thickness):
        rim = Part.makeCylinder(outer, thickness, center+axis*start, axis)
        bore = Part.makeCylinder(inner, thickness+.4, center+axis*(start-.2), axis)
        return rim.cut(bore)

    base = ring(6.90, 3.18, 0, .68)
    outside = ring(6.85, 6.31, .68, .39)
    inner = ring(4.45, 3.18, .68, .59)
    segments = ring(5.86, 5.07, .68, .68)
    for degree in (0, 120, 240):
        notch = Part.makeBox(1.8, 2.6, 2.9, center+V(-.9, -2, 4.6))
        notch.rotate(center, axis, degree)
        segments = segments.cut(notch)
    indicator, = base.fuse([outside, inner, segments]).removeSplitter().Solids
    indicator.Placement = doc.UtilityBarrelLeft.Placement.multiply(indicator.Placement)
    doc.UtilityIndicatorLeft.Shape = indicator


def rounded_button(doc):
    """Round the projecting red key on the barrel."""
    button = doc.UtilitySwitchRedLeft
    sh = button.Shape.copy()
    mount = sh.Placement
    sh.Placement = App.Placement()
    top = sh.optimalBoundingBox(False, False).ZMax
    sh = sh.makeFillet(.88, [edge for edge in sh.Edges if edge.CenterOfMass.z > top-.01])
    groove = Part.makeTorus(2.11, .155, V(0, 0, top))
    sh, = sh.cut(groove).Solids
    sh.Placement = mount
    button.Shape = sh
