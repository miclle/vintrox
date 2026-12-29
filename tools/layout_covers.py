"""Service openings and evidence against removing whole skins."""

import FreeCAD as App
import Part

from layout_access import sweep_boxes
from layout_geometry import EPS_VOLUME, PANEL, WOOFER, Item, V, block, bounds, common_volume, mm, valid
from study_layout_interfaces import ROOF, TRIM

REAR_INSERTS = {
    "NozzleCover": ("BassNozzleShell", "喷口检修组件 · 外罩"),
    "NozzleFrame": ("RearStructuralFrame", "喷口检修组件 · 外框"),
    "NozzleLiner": ("RearRecessLiner", "喷口检修组件 · 内衬"),
    "NozzlePanel": ("RearServicePanel", "喷口检修组件 · 后板"),
}
INSERTS = {
    "FrontInsert": ("ScreenBezel", "前抽式屏幕内框"),
    "SlotHatch": (ROOF, "光驱上提检修盖"),
    **REAR_INSERTS,
}


def nozzle_cover(source, changes, probes, moving, p):
    """A stepped parting plane retains the plaque, lamps and mouth decoration."""
    cylinder, = [f.Surface for f in source[WOOFER].Faces if isinstance(f.Surface, Part.Cylinder)]
    frame = App.Placement(cylinder.Center, App.Rotation(V(0, 0, 1), cylinder.Axis))
    gap, travel = p["nozzle_gap"], p["nozzle_travel"]
    if min(gap, travel) <= 0:
        raise ValueError("Expected positive nozzle clearance and travel")

    def mask(margin=0, stroke=0):
        bodies = []
        for x, y, z, u, v, w in p["nozzle_local_boxes"]:
            s = block(x-margin, y-margin, z-margin, u+margin, v+margin, w+stroke+margin)
            s.Placement = frame
            bodies.append(s)
        return bodies[0].fuse(bodies[1:]).removeSplitter()

    moving_region, clearance = mask(), mask(gap)
    for insert, (parent, _) in REAR_INSERTS.items():
        original = changes.get(parent, source[parent])
        changes[parent] = original.cut(clearance)
        changes[insert] = original.common(moving_region)

    attached = {k for k in source if k.startswith("NozzlePetal")}
    attached.update({"BassDustCap", "BassVisualCone", "BassInnerThroat", "BassNozzleRolledLip",
                     "BassSpeakerGasket", "BassNozzleMouthRing", "BassSideStripe0_2", "BassSideStripe1_2",
                     "BassWarningPlaque", "BassWarningRedBand", "BassWarningCaption", "BassWarningHeading",
                     "RearCyanLowerLeft", "RearCyanLowerRight"})
    # Certify that every carried decoration is enclosed, including the lettering.
    for key in sorted(attached):
        s = source[key].copy()
        s.Placement = frame.inverse().multiply(s.Placement)
        bb = bounds(s)
        if any(all(a >= x-1e-6 and b <= y+1e-6 for a, b, x, y in zip(bb, bb[3:], box, box[3:]))
               for box in p["nozzle_local_boxes"]):
            continue
        if source[key].cut(moving_region).Volume > EPS_VOLUME:
            raise ValueError(f"Moving envelope does not contain {key}")
    probes["RemoveNozzle"] = Item("拆卸试探 · 喷口外罩沿轴抽出", mask(stroke=travel),
                                    "service", "f2b05d", "trial")
    moving["RemoveNozzle"] = sorted(attached.union(REAR_INSERTS))


def split_covers(source, changes, probes, moving, p):
    """Separate the small openings without moving the hood, handle or cooling fins."""
    margin, gap = p["front_lip_beyond_panel"], p["part_gap"]
    w, d = p["slot_cover_width_depth"]
    if min(margin, gap, w, d, p["front_travel"], p["slot_travel"]) <= 0:
        raise ValueError("Non-positive service opening or withdrawal")
    x0, _, z0, x1, _, z1 = bounds(source[PANEL])

    def front(extra):
        rim = margin + extra
        return block(x0-rim, -24, z0-rim, x1+rim, 0, z1+rim)

    def roof(extra):
        y = p["slot_centre_y"]
        return block(-w/2-extra, y-d/2-extra, 220, w/2+extra, y+d/2+extra, 310)

    # The original lip stays on the fixed side. Clear just the interfering corners.
    changes["BezelLip"] = source["BezelLip"].cut(front(gap))
    for insert, envelope in (("FrontInsert", front), ("SlotHatch", roof)):
        parent = INSERTS[insert][0]
        before = changes.get(parent, source[parent])
        changes[insert] = before.common(envelope(0))
        changes[parent] = before.cut(envelope(gap))
    nozzle_cover(source, changes, probes, moving, p)
    for name in changes:
        if len(valid(name, changes[name]).Solids) != 1:
            raise ValueError(f"Unexpected fragment in {name}")

    window = ["FrontInsert", "ScreenCurvedCover", "ActiveArea200x150"]
    window.extend(k for k in source if k.startswith("Pixel"))
    scene = {**source, **changes}
    for key, label, members, delta in (
            ("RemoveWindow", "屏幕内框及显示示意前抽", window, [0, -p["front_travel"], 0]),
            ("RemoveHatch", "进碟口连检修盖上提", ["SlotHatch", TRIM], [0, 0, p["slot_travel"]])):
        body = sweep_boxes([scene[k] for k in members], [delta], True)
        probes[key] = Item("拆卸试探 · "+label, body, "service", "f2b05d", "trial")
        moving[key] = members


def skin_witnesses(source):
    """A single positive intersection disproves each assumed rigid withdrawal."""
    axis, = [f.Surface.Axis for f in source[WOOFER].Faces if isinstance(f.Surface, Part.Cylinder)]
    rows = {}
    for part, obstacle, delta in (
            ("ScreenBezel", "BrowUnderside", V(0, -15, 0)),
            ("BezelLip", "ProjectingBrow", V(0, -15, 0)),
            ("RoofRaisedRib1", "HandleGrip", V(0, 0, 35)),
            ("BassInnerThroat", "NozzlePetal1", axis*5)):
        original, fixed = source[part], source[obstacle]
        shifted = original.copy()
        shifted.translate(delta)
        rows[part] = {"obstacle": obstacle, "movement_xyz": list(map(mm, delta)),
                      "installed_mm3": mm(common_volume(original, fixed)),
                      "moved_mm3": mm(common_volume(shifted, fixed))}
        if part == "BassInnerThroat":
            # Retain the old shell witness even when the replacement bore clears it.
            checks = ["BassNozzleShell", "BassNozzleRolledLip", "BassNozzleMouthRing",
                      "BassSpeakerGasket", *(f"NozzlePetal{i}" for i in range(12))]
            rows[part]["moved_by_obstacle_mm3"] = {
                name: mm(common_volume(shifted, source[name])) for name in checks}
    return rows


def release_sets(layout, shell):
    """Explicit dependencies keep a cleared channel distinct from a blocked cover."""
    roof = {"SlopedUpperArmour", "SlotHatch", TRIM}
    roof.update(k for k in shell if k.startswith(("RoofAccess", "RoofRaisedRib")))
    stereo = {"AmpFeed", "AmpSupply", "LeftPair", "RightPair"}
    sub = {"BassFeed", "WooferPair", "BassSupply", "DacSupply"}
    power = {"PiPower", "BatteryPath", "DriverPower", "HubPower", "DacSupply",
             "AmpSupply", "BassSupply", "InletPath"}
    dac = {"DacPlug", "DigitalAudio", "DacSupply", "LineLeft", "LineRight", "AmpFeed", "BassFeed"}
    battery = {"PiPower", "BatteryPath"}
    plan = {}

    def stage(name, parents=(), disconnect=(), assume=()):
        key = "Remove"+name
        requires = ["Remove"+p for p in parents]
        removed = set(disconnect) | set(assume)
        for prior in requires:
            removed.update(layout.moving[prior], plan[prior]["release"])
        plan[key] = {"requires": requires, "disconnect": sorted(disconnect),
                     "assumed_skin_removal": sorted(assume), "release": sorted(removed)}

    stage("Window")
    stage("Hatch")
    stage("Front", ["Window"], {"FlexLink"})
    stage("DisplayDriver", ["Front"], {"MiniHdmiPlug", "DisplayPowerPlug", "VideoLink", "DriverPower"})
    stage("Storage", ["DisplayDriver"], {"StoragePlug", "StorageLink"})
    stage("Computer", ["Storage"], {"PiPower", "PiPowerPlug", "PiUsbPlug", "PiAudioPlug",
                                    "PiVideoPlug", "HubLink", "DigitalAudio"})
    stage("BatteryLift", ["Storage"], battery)
    stage("BatteryDirect", ["Storage"], battery)
    stage("Optical", ["Hatch"], {"DriveLink"})
    stage("Hub", ["Front"], {"HubPower", "HubUpPlug", "HubDrivePlug", "HubStoragePlug",
                             "StorageLink", "DriveLink", "HubLink"})
    # Preserve the earlier tests conditional on releasing the complete roof.
    stage("Stereo", disconnect=stereo, assume=roof)
    stage("Power", disconnect=power, assume=roof)
    stage("Dac", disconnect=dac, assume=roof)
    stage("Sub", disconnect=sub, assume=roof)
    stage("SubBypass", disconnect=sub, assume=roof)
    stage("Left", ["Optical", "Stereo"], {"DigitalAudio", "DacPlug"})
    stage("Right", ["Optical", "Power"], {"RightPair"})
    stage("Nozzle")
    stage("Woofer", ["Nozzle"], {"WooferPair"})
    # A longer alternative leaves the roof, handle and rear heat sink in place.
    stage("LeftForward", ["Computer", "Optical"], {"LeftPair"})
    stage("RightForward", ["Computer", "Optical", "Hub"], {"RightPair"})
    stage("StereoForward", ["LeftForward"], stereo)
    stage("PowerForward", ["RightForward"], power)
    stage("DacForward", ["StereoForward"], dac)
    stage("SubForward", ["PowerForward"], sub)
    for key, members in layout.moving.items():
        if layout.items[key].group == "pull":
            wires = [name for name, r in layout.wire_data.items() if members[0] in r["between"]]
            if len(wires) != 1:
                raise ValueError(f"Expected one attached cable for {key}")
            plan[key] = {"requires": [], "disconnect": wires, "assumed_skin_removal": [], "release": wires}
    if set(plan) != set(layout.moving):
        raise ValueError("Missing service paths or release dependencies")
    return plan
