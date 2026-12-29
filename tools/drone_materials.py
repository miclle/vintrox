"""Surface finishes for real Drone CAD triangles, in Blender metres.

No displacement, masking, geometry editing, camera correction or alpha changes.
"""
import bpy


def _kind(name, material):
    if name.startswith(("WingEdge", "WingPaint", "WingInnerPaint", "WingFoldFacet",
                        "WingRaisedFace", "WingSpine")):
        return "crimson" if "Left" in name else "saffron"
    if name.startswith(("SideFrontSpine", "CheekPerforatedPanel")) and 'Liner' not in name:
        return "gunmetal"
    if name.startswith(("RearRailCarrier", "RearStructuralFrame")):
        return "champagne"
    if name.startswith(("BassNozzleShell", "BassNozzleRolledLip")):
        return "copper"
    if name.startswith("LowerPod_"):
        return "nozzle_enamel"
    if name.startswith(("NozzlePetalHinge", "LowerPodRim")):
        return "nozzle_hinge"
    if name.startswith(("NozzlePetalRidge", "LowerPodPetalRidge", "NozzlePetalGuide", "LowerPodEdgeRail")):
        return "piston"
    if name.startswith(("NozzlePetalEdgeRail", "NozzlePetalEndHem", "ControlRailLip")):
        return "trim"
    if name.startswith(("UtilityCollar", "NozzlePetalInset")):
        return "oxidized"
    if name.startswith(("LowerPodRib", "NozzlePetal")):
        return "shutter"
    if name.startswith(("ProjectingBrow", "SideGuard", "SlopedUpperArmour", "RoofSideClosure",
                        "SideClosure", "MainEnclosureShell", "FrontCheek")) and material == "paint":
        return "ochre"
    if name.startswith(("BezelLip", "HoodEdge")):
        return "bronze"
    if name.startswith(("Antenna", "ControlKeyBed", "BrowUnderside")):
        return "matte"
    if name.startswith("RearBeaconBase"):
        return "garnet"
    if name.startswith("CyanSideTube"):
        return "inset_tube"
    if name.startswith(("KnobFace", "CheekKnob", "ControlKnob")):
        return "dial"
    if name.startswith("RearArmourCheek"):
        return "rear_enamel"
    if name.startswith(("VentBacking", "SideSocketBase", "RearPortRail")):
        return "recess"
    if name.startswith(("SpeakerHubNeck", "SpeakerOuterLip", "SpeakerCentre", "SpeakerSurround")):
        return "hub"
    if name.startswith(("HoodShoulderPlate", "HoodShoulderCrown")):
        return "brow"
    if name.startswith(("UtilityFrontLens", "RearBeaconLens")):
        return "lens"
    if name.startswith("RedKey"):
        return "keycap"
    if name.startswith(("CheekVent", "CheekArrow", "UtilityControl", "RearRail",
                        "CheekButton", "BassWarning", "RearRedInsert", "UtilitySwitch")) and material == "paint":
        return "satin"
    if name.startswith(("PerforatedSpeakerFlange", "SpeakerScallopCollar")):
        return "steel"
    if name.startswith("GripBand"):
        return "wrap"
    if name.startswith(("HandleGrip", "RearCoolingFin")):
        return "cast_metal"
    if name.startswith(("KnobRing", "UtilityLED")):
        return "dial_ring" if name.startswith("KnobRing") else "emission"
    if name.startswith(("RearBeacon", "UtilityIndicatorLeft")) and material == "red_light":
        return "ruby"
    if name.startswith(("ScreenBezel", "SpeakerLipTrim", "SpeakerVisualCone")):
        return "graphite"
    if name.startswith(("WingStripe", "WingHubMark", "HoodMark", "HandleMark")):
        return "transfer"
    return material


class Surface:
    """Small helpers for explicit metric texture nodes."""
    def __init__(self, tree):
        self.tree = tree
        tree.nodes.clear()
        self.shader = self.node('BsdfPrincipled')
        self.position = self.node('NewGeometry')
        self.connect(self.node('OutputMaterial'), 'Surface', self.shader.outputs['BSDF'])

    def node(self, name):
        return self.tree.nodes.new("ShaderNode"+name)

    def connect(self, node, key, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, node.inputs[key])
        else:
            node.inputs[key].default_value = value

    def set(self, key, value):
        self.connect(self.shader, key, value)

    def ramp(self, source, stops):
        ramp = self.node('ValToRGB')
        strip = ramp.color_ramp
        for i, (pos, col) in enumerate(stops):
            elem = strip.elements[i] if i < 2 else strip.elements.new(pos)
            elem.position = pos
            elem.color = (*col, 1)
        self.connect(ramp, 'Fac', source)
        return ramp.outputs['Color']

    def scale(self, vector, size):
        node = self.node('VectorMath')
        node.operation = 'MULTIPLY'
        self.connect(node, 0, vector)
        self.connect(node, 1, size)
        return node.outputs[0]

    def noise(self, frequency, detail=3, stretch=None):
        node = self.node('TexNoise')
        vector = self.position.outputs['Position']
        if stretch is not None:
            vector = self.scale(vector, stretch)
        self.connect(node, 'Vector', vector)
        self.connect(node, 'Scale', frequency)
        self.connect(node, 'Detail', detail)
        return node.outputs['Fac']

    def math(self, operation, a, b):
        node = self.node('Math')
        node.operation = operation
        self.connect(node, 0, a)
        self.connect(node, 1, b)
        return node.outputs[0]

    def mix(self, mode, a, b, weight):
        node = self.node('MixRGB')
        node.blend_type = mode
        self.connect(node, 0, weight)
        self.connect(node, 1, a)
        self.connect(node, 2, b)
        return node.outputs['Color']

    def bump(self, source, strength, depth, radius=0):
        node = self.node('Bump')
        self.connect(node, 'Strength', strength)
        self.connect(node, 'Distance', depth)
        self.connect(node, 'Height', source)
        if radius:
            bevel = self.node('Bevel')
            bevel.samples = 3
            self.connect(bevel, 'Radius', radius)
            self.connect(node, 'Normal', bevel.outputs['Normal'])
        self.set('Normal', node.outputs['Normal'])

    def coating(self, rgb, kind):
        """Mottled enamel, exposed edges and isolated fine scratches."""
        pigment = self.noise(25, 5)
        grain = self.noise(560, 3)
        chips = self.noise(315, 4)
        scratches = self.noise(51, 2, (.55, 19, 38))
        red = rgb[0] > 3*rgb[1]
        bright = (.54, .88, 1.32) if red else (1.08, .97, .78)
        dark = (.241, .32, .42) if red else (.60, .51, .44)
        paint = self.ramp(pigment, [(.29, tuple(v*c for v,c in zip(rgb, dark))),
                                    (.67, tuple(v*c for v,c in zip(rgb, bright))),
                                    (.48, tuple(v*(.447 if red else .82) for v in rgb))])
        # Convex edges wear faster. Noise breaks up the metal glint.
        wear = self.math('MULTIPLY', self.math('SUBTRACT', self.position.outputs['Pointiness'], .5), 1.45)
        cuts = self.math('GREATER_THAN', scratches, .797)
        flecks = self.math('ADD', chips, self.math('ADD', wear, self.math('MULTIPLY', cuts, .17)))
        weight = self.ramp(flecks, [(.744, (0,)*3), (.859, (.46,)*3), (.792, (.089,)*3)])
        exposed = self.ramp(grain, [(.31, (.06,.046,.038)), (.68, (.52,.47,.36))])
        colour = self.mix('MIX', paint, exposed, weight)
        self.set('Base Color', colour)
        self.set('Roughness', self.ramp(chips, [(.32, (.23,)*3), (.67, (.39,)*3)]))
        self.set('Metallic', .29 if kind=='paint' else .13)
        self.set('Coat Weight', .215)
        self.set('Coat Roughness', .23)
        relief = self.math('SUBTRACT', grain, self.math('MULTIPLY', weight, 1.8))
        self.bump(relief, .26, .00020, .00057)

    def metal(self, rgb, kind):
        grit = self.noise(135, 3)
        brushed = self.noise(135, 2, (1.4, 12, 5))
        colour = self.ramp(grit, [(.32, tuple(v*.82 for v in rgb)),
                                  (.68, tuple(v*1.12 for v in rgb))])
        self.set('Base Color', colour)
        self.set('Metallic', .74 if kind != 'cast_metal' else .5)
        low = {'trim': .14, 'cast_metal': .28, 'graphite': .17}.get(kind, .21)
        self.set('Roughness', self.ramp(brushed, [(.32, (low,)*3), (.68, (low+.16,)*3)]))
        self.bump(brushed, .085, .000085, .00029)

    def tape(self, rgb):
        base = self.noise(51, 4)
        fibres = self.noise(280, 2, (.45, 5.6, 6.3))
        hue = self.ramp(base, [(.30, tuple(v*.38 for v in rgb)), (.72, tuple(v*.82 for v in rgb))])
        self.set('Base Color', hue)
        self.set('Sheen Weight', .013)
        self.set('Roughness', .51)
        self.bump(fibres, .32, .00028, .0003)

    def screen(self, rgb, kind):
        # Match the whole face matrix in world space. The measured LCD is flat.
        coords = self.scale(self.position.outputs['Position'], (1., 0., 1.25))
        delta = self.node('VectorMath')
        delta.operation = 'DISTANCE'
        self.connect(delta, 0, coords)
        self.connect(delta, 1, (.002, 0, .176))
        if kind == 'screen' and rgb[1] > 1.4*rgb[0]:
            face = self.ramp(delta.outputs['Value'], [(.015, (.415,.915,.26)),
                 (.135, (.002,.024,.0008)), (.059, (.355,.802,.215)), (.104, (.108,.452,.08))])
        elif kind == 'screen_ink':
            face = (rgb[0]+.034, rgb[1]+.058, rgb[2]+.027, 1.)
        else:
            face = (*rgb, 1.)
        stripe = self.node('TexWave')
        stripe.bands_direction = 'DIAGONAL'
        self.connect(stripe, 'Vector', self.scale(self.position.outputs['Position'], (1., 0., 1.)))
        self.connect(stripe, 'Scale', 218.)
        raster = self.mix('MULTIPLY', face, stripe.outputs['Color'], .67 if kind=='screen_ink' else .12)
        self.set('Base Color', raster)
        self.set('Emission Color', raster)
        self.set('Emission Strength', .35 if kind == 'screen' else .17)
        self.set('Specular IOR Level', .05)
        self.set('Roughness', .27)


def material(color, kind, name=""):
    """Map original display RGB to a finish, without touching saved colours."""
    kind = _kind(name, kind)
    key = f'{kind}_{tuple(round(v*255) for v in color)}'
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    s = Surface(mat.node_tree)
    rgb = tuple(((v+.055)/1.055)**2.4 if v > .04045 else v/12.92 for v in color)
    s.set('Base Color', (*rgb, 1.))
    if kind in ('paint', 'transfer'):
        s.coating(tuple(.72*v for v in rgb) if kind == 'transfer' else rgb, kind)
    elif kind == 'gunmetal':
        s.metal(tuple(v*f for v, f in zip(rgb, (1.08, .92, .74))), 'cast_metal')
        s.set('Metallic', .35)
        s.set('Roughness', .495)
    elif kind == 'saffron':
        s.coating(tuple(v*f for v, f in zip(rgb, (1.20, 1.23, 1.46))), 'paint')
        s.set('Metallic', .18)
        s.set('Coat Weight', .25)
        s.set('Roughness', .381)
    elif kind == 'crimson':
        s.coating(tuple(v*f for v, f in zip(rgb, (.96,.8,.9))), 'paint')
        s.set('Metallic', .51)
        s.set('Specular IOR Level', .16)
        s.set('Roughness', .38)
        s.set('Coat Weight', .075)
    elif kind == 'champagne':
        s.coating(tuple(v*f for v, f in zip(rgb, (1.,1.24,1.95))), 'paint')
        s.set('Metallic', .46)
        s.set('Roughness', .34)
    elif kind == 'nozzle_enamel':
        s.coating(tuple(v*f for v, f in zip(rgb, (1.9, 2.5, 2.15))), 'paint')
        s.set('Roughness', .41)
        s.set('Metallic', .23)
    elif kind in ('piston', 'nozzle_hinge'):
        scale = .45 if kind == 'piston' else 2.1
        s.metal(tuple(v*scale for v in rgb), 'trim')
        s.set('Metallic', .82)
        s.set('Roughness', .3 if kind == 'piston' else .34)
    elif kind == 'shutter':
        s.metal(tuple(.006+v*f for v, f in zip(rgb, (.40, .33, .37))), 'metal')
        s.set('Roughness', .285)
        s.set('Metallic', .66)
    elif kind == 'copper':
        s.coating(tuple(v*f for v, f in zip(rgb, (1.28, 1.52, 1.32))), 'paint')
        s.set('Metallic', .45)
        s.set('Roughness', s.ramp(s.noise(82, 3), [(.32,(.27,)*3),(.67,(.49,)*3)]))
        s.set('Coat Weight', .11)
        s.set('Specular IOR Level', .27)
    elif kind == 'oxidized':
        s.metal(tuple(v*.44 for v in rgb), 'cast_metal')
        s.set('Roughness', .42)
        s.set('Metallic', .38)
    elif kind == 'keycap':
        s.set('Emission Color', (.42, .023, .057, 1))
        s.set('Emission Strength', .22)
        s.set('Roughness', .34)
        s.set('Coat Weight', .16)
        s.bump(s.noise(110, 3), .12, .00010, .00032)
    elif kind == 'ochre':
        s.coating(tuple(v*.61 for v in rgb), 'paint')
        s.set('Metallic', .36)
        s.set('Coat Weight', .13)
        s.set('Coat Roughness', .28)
    elif kind == 'bronze':
        s.metal(tuple(v*f for v, f in zip(rgb, (.52,.42,.32))), 'trim')
        s.set('Metallic', .42)
        s.set('Roughness', .35)
        s.set('Specular IOR Level', .22)
    elif kind == 'matte':
        s.set('Specular IOR Level', .145)
        s.set('Roughness', .46)
        s.bump(s.noise(235, 3), .13, .00012)
    elif kind == 'garnet':
        s.set('Base Color', (*(v*.24 for v in rgb), 1.))
        s.set('Roughness', .34)
        s.set('Metallic', .52)
        s.set('Coat Weight', .25)
    elif kind == 'inset_tube':
        s.set('Emission Color', (*rgb, 1))
        s.set('Emission Strength', .645)
        s.set('Roughness', .185)
        s.set('Coat Weight', .65)
    elif kind == 'dial':
        s.metal(tuple(.01 + .91*v for v in rgb), 'cast_metal')
        s.set('Metallic', .39)
        s.set('Roughness', .31)
        s.set('Coat Weight', .4)
        s.set('Coat Roughness', .22)
    elif kind == 'rear_enamel':
        # A smoother lacquer over the rounded return catches the tall strip lights.
        s.coating(tuple(v*.405 for v in rgb), 'paint')
        s.set('Metallic', .265)
        s.set('Coat Weight', .82)
        s.set('Coat Roughness', .084)
        s.set('Coat Normal', s.position.outputs['Normal'])
    elif kind in ('metal', 'trim', 'cast_metal', 'graphite'):
        s.metal(rgb, kind)
    elif kind == 'recess':
        s.set('Specular IOR Level', .06)
        s.set('Roughness', .83)
    elif kind == 'hub':
        s.set('Base Color', (.032, .030, .028, 1.))
        s.set('Metallic', .42)
        s.set('Roughness', .265)
        s.set('Coat Weight', .30)
        s.set('Coat Roughness', .245)
        s.bump(s.noise(175,3), .12, .00009, .00034)
    elif kind == 'brow':
        s.set('Specular IOR Level', .29)
        s.set('Metallic', .23)
        s.set('Coat Weight', .16)
        s.set('Coat Roughness', .37)
        s.set('Roughness', .394)
        s.set('Base Color', s.ramp(s.noise(39,4), [(.29,tuple(v*.62 for v in rgb)),(.67,tuple(v*.96 for v in rgb))]))
        s.bump(s.noise(215,4), .22, .00011, .00053)
    elif kind == 'lens':
        s.set('Roughness', .18)
        s.set('Coat Weight', .76)
        s.set('Coat Roughness', .16)
        s.set('Emission Color',(1.,.045,.083,1.))
        s.set('Emission Strength', 1.33)
    elif kind == 'satin':
        s.set('Specular IOR Level', .26)
        s.set('Roughness', .405)
        s.set('Metallic', .18)
        s.bump(s.noise(230, 3), .09, .00014, .00016)
    elif kind == 'steel':
        s.set('Roughness', .275)
        s.set('Metallic', .59)
        s.set('Base Color', (*(v*1.72 for v in rgb), 1.))
        s.bump(s.noise(85, 3, (1., 8., 2.)), .16, .00008, .0005)
    elif kind == 'wrap':
        s.tape(tuple(v*f for v, f in zip(rgb, (1.44,1.22,1.11))))
    elif kind in ('screen', 'screen_ink'):
        s.screen(rgb, kind)
    elif kind == 'glass':
        s.set('Base Color', (.977,1.,.959,1.))
        s.set('Transmission Weight', 1.)
        s.set('IOR', 1.155)
        s.set('Specular IOR Level', .14)
        s.set('Roughness', .052)
        s.bump(s.noise(70,3), .034, .00013)
    elif kind == 'ink':
        s.set('Roughness', .74)
        s.set('Specular IOR Level', .12)
    elif kind in ('emission', 'red_light', 'dial_ring'):
        s.set('Emission Color', (*rgb, 1))
        s.set('Emission Strength', {'emission':5.3,'red_light':.5,'dial_ring':1.4}[kind])
        s.set('Roughness', .22)
        s.set('Coat Weight', .6)
        s.set('Coat Roughness', .17)
    elif kind == 'ruby':
        s.set('Base Color', (.21, .003, .004, 1))
        s.set('Emission Color', (1., .039, .085, 1))
        s.set('Emission Strength', .223)
        s.set('Specular IOR Level', .22)
        s.set('Roughness', .31)
        s.set('Coat Weight', .25)
        s.set('Coat Roughness', .19)
    elif kind in ('rubber','cable'):
        s.set('Roughness', .48 if kind=='rubber' else .29)
        s.set('Coat Weight', .16)
        s.set('Coat Roughness', .22)
        s.bump(s.noise(320, 2), .12, .00016)
    return mat


def setup_studio(scene, ground, area_light):
    """Use a matte sweep and area reflections, leaving alpha and CAD untouched."""
    scene.view_settings.exposure = -1.0
    floor = bpy.data.materials.new('PaperSweep')
    floor.use_nodes = True
    matte = Surface(floor.node_tree)
    # A charcoal centre fades into black paper beyond the four feet.
    distance = matte.node('VectorMath')
    distance.operation = 'DISTANCE'
    matte.connect(distance, 0, matte.position.outputs['Position'])
    matte.connect(distance, 1, (0., .085, ground.location.z))
    paper = matte.ramp(distance.outputs['Value'], [
        (.18, (.024, .028, .033)), (.81, (.0001, .0001, .0001)),
        (.36, (.014, .016, .019)), (.58, (.0012, .0014, .0016))])
    matte.set('Base Color', paper)
    matte.set('Roughness', .88)
    matte.set('Specular IOR Level', .005)
    ground.data.materials.append(floor)
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get('Background')
    background.inputs['Color'].default_value = (.002, .002, .002, 1.)
    background.inputs['Strength'].default_value = 1.
    area_light('KeySoftbox', (420, -470, 740), 11.35, .55, (1, .82, .65))
    area_light('CoolFill', (-480, -150, 400), 5.95, .54, (1., .85, .78))
    area_light('RearRim', (100, 620, 620), 15, .48, (.83, .91, 1))
    area_light('FrontFill', (0, -650, 250), 4, .51, (1, 1, 1))
    area_light('ScreenReflection', (400, -800, 525), 1.8, .12, (1, 1, 1), target=(0, 0, 150))
    area_light('LowerSoftbox', (0, -420, 20), 2.6, .45, (.8, .9, 1), target=(0, 100, 30))
    area_light('CableEdge', (-555, 550, 153), 2.3, .34, (.97, .83, .76))
    area_light('RearWall', (-35, 725, 205), 1.405, .415, (1., .87, .71), target=(0, 210, 155))

    def strip(name, location, strength, width, height, color, target):
        area_light(name, location, strength, width, color, target=target)
        source = bpy.data.lights[name]
        source.shape = 'RECTANGLE'
        source.size_y = height

    strip('SpeakerRim', (-615, 410, 325), 3.6, .086, .53, (.79, .93, 1), (-122, 153, 160))
    strip('EdgeStrip', (-260, -440, 535), 3, .55, .055, (.91, .97, 1.), (0, 80, 175))
    strip('Reflector', (372, -620, 463), 2.1, .092, .45, (1, 1, 1), (0, 0, 150))
    strip('Sill', (65, -530, 34), 1.0, .17, .022, (1, .84, .8), (0, 0, 65))
    strip('RearStrip', (-358, 7470, -485), 157, .31, 2.55, (1, .87, .66), (0, 245, 185))
    strip('RightBounce', (682, -45, 385), 7.6, .305, .39, (1, .93, .81), (110, 93, 162))
    strip('OutletRim', (124, 470, -320), 2.7, .45, .044, (.91, .93, 1), (0, 195, 100))
    strip('LeftSill', (-396, -108, -160), 1.95, .07, .39, (1, .87, .73), (-108, 68, 29))
    strip('RightSill', (396, 108, -120), 2.3, .09, .34, (.93, .94, 1), (108, 68, 29))
