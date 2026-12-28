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


def legend_shapes(angle):
    """A tangential plate and six raised ink shapes. Read along -Y from the left."""
    theta = math.radians(angle)
    normal = V(math.sin(theta), 0, math.cos(theta))
    up = V(math.cos(theta), 0, -math.sin(theta))
    right = V(0, -1, 0)
    origin = V(-132, 115, 77)

    def point(u, v, h):
        return origin + u*right + v*up + h*normal

    def face(coords, h):
        return Part.Face(Part.makePolygon([point(u, v, h) for u, v in coords+[coords[0]]]))

    strip = face([(-14.2, -1.0), (14.2, -1.0), (14.2, 1.0), (-14.2, 1.0)], 20.87)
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
    for char, x in zip('ON-OFF', (-10, -7.85, -2.6, 5.1, 7.26, 9.13)):
        if char == 'O':
            center = point(x+.86, 0, 21.41)
            outer = Part.makeCylinder(.815, .125, center, normal)
            inner = Part.makeCylinder(.48, .32, center-.1*normal, normal)
            letters.append(outer.cut(inner))
        else:
            outline = face([(u+x, v-.81) for u, v in glyphs[char]], 21.41)
            letters.append(outline.extrude(.125*normal))
    return plate, Part.makeCompound(letters)


def switch_legend(doc, angle):
    """Reuse two saved colours. No font, texture or renderer overlay is required."""
    plate, letters = legend_shapes(angle)
    additions = {}
    for key, label, shape, source in (
        ('UtilitySwitchPlateLeft', '左侧外挂筒开关铭牌', plate, doc.CheekUtilityLabelRight),
        ('UtilitySwitchTextLeft', '左侧外挂筒开关标字', letters, doc.UtilityLegendRight),
    ):
        shape.Placement = doc.UtilityBarrelLeft.Placement.multiply(shape.Placement)
        obj = doc.addObject('Part::Feature', key)
        obj.Label = label
        obj.Shape = shape
        obj.addProperty('App::PropertyString', 'RenderMaterial', 'Appearance')
        obj.RenderMaterial = source.RenderMaterial
        obj.ViewObject.ShapeColor = tuple(source.ViewObject.ShapeColor[:3])
        obj.ViewObject.DisplayMode = 'Shaded'
        obj.ViewObject.Visibility = True
        additions[key] = (label, len(shape.Solids), list(obj.ViewObject.ShapeColor[:3]))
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
