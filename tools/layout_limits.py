"""One-factor changes against the same trial shell. These are not supplier tolerances."""

from math import pi

import Part

from layout_geometry import Obstacles, V, block, bounds, mm
from layout_routes import centreline, sweep


def shifted(shape, x=0, y=0):
    trial = shape.copy()
    trial.translate(V(x, y, 0))
    return trial


def limit_checks(layout, shell):
    shapes = layout.installed()
    trials = {}
    for name, key, offsets in (
            ("panel_gap_g", "BackFlex", [(0, g) for g in (0, .3, .6, 1, 2)]),
            ("disc_offsets", "DiscOutside", [(x, 0) for x in (2, 2.5, -2.5)]
             + [(0, y) for y in (1, 1.9, 2, -2)])):
        shape = layout.items[key].shape
        trials[name] = [{"delta_xy": [x, y], **shell.measure(shifted(shape, x, y))} for x, y in offsets]

    # Keep superseded cable paths out of the installed assembly. The first
    # path ended at the old DAC location. Only its shell distance is relevant.
    alternatives = layout.params["routes"]["audio_trials"]
    dia, radius, path = alternatives["gpio_alternative"]
    old = [[x-2 if i >= 3 else x, y, z] for i, (x, y, z) in enumerate(path)]
    peers = Obstacles({k: v for k, v in shapes.items() if k not in ("DigitalAudio", "PiAudioPlug", "DacPlug")})
    for name, (dia, radius, xyz) in {"digital_audio_before": (dia, radius, old), **alternatives}.items():
        wire, tangent = centreline(xyz, radius)
        circle = Part.Wire(Part.makeCircle(dia/2, V(*xyz[0]), tangent))
        lead = sweep(wire, circle, pi*dia**2/4)
        trials[name] = {"points_xyz": xyz, "length_mm": mm(wire.Length), **shell.measure(lead)}
        if name != "digital_audio_before":
            trials[name]["peers_without_usb_audio"] = peers.measure(lead)

    # The installed windows have already been checked against every peer.
    # Here bound their possible X extension by the shell alone at fixed Y/Z.
    # Extending a window also requires moving its lead and checking all peers again.
    for side, sign in (("Left", -1), ("Right", 1)):
        x0, y0, z0, x1, y1, z1 = bounds(shapes[side+"Space"])
        inner, outer = sorted([abs(x0), abs(x1)])
        result = []
        for a, b in ((inner-4, outer), (inner-1, outer), (inner, outer), (inner, 91), (inner, 94)):
            lo, hi = sorted([sign*a, sign*b])
            test = block(lo, y0, z0, hi, y1, z1)
            result.append({"abs_x": [mm(a), mm(b)], "width": mm(b-a), **shell.measure(test)})
        trials[side+"_window_shell_only"] = result
    return trials
