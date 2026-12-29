"""Necessary length tests for connector translation with fixed exit tangents, in millimetres."""

from itertools import product
from math import acos, gcd, hypot, sin
from pathlib import Path

from verify_drone_current_delivery import digest, read, require


def difference(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def unit(a):
    n = hypot(*a)
    return tuple(v/n for v in a)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


DIRECTIONS = [unit(v) for v in product(range(-2, 3), repeat=3) if gcd(*v) == 1]


def necessary_length(delta, start, end, radius):
    """Lower bound using endpoint turning losses along several unit directions.

    For chord length d, the first and last d/2 of the cable are disjoint.
    At distance s from an end, the tangent still makes at least angle
    max(0, theta - s/R) with the projection direction. Integrating
    1 - cos(angle) on each end gives a minimum loss of projected length.
    Both tangents point along the path from the first end to the second.
    """
    d = hypot(*delta)
    if d == 0 or radius <= 0:
        raise ValueError("Expected distinct ends and a positive trial radius")
    best, witness = d, unit(delta)
    for direction in DIRECTIONS + [witness]:
        minimum = dot(delta, direction)
        for tangent in (start, end):
            theta = acos(max(-1., min(1., dot(direction, tangent))))
            q = min(theta, d/(2*radius))
            minimum += radius*(q - sin(theta) + sin(theta-q))
        if minimum > best:
            best, witness = minimum, direction
    return best, witness


def evaluate(steps, fit, paths, plugs):
    """Report the worst necessary condition at a stop, never a flexible-cable fit."""
    results = {}
    for key, route in fit["routes"].items():
        a, b = route["between"]
        if not plugs.intersection([a, b]):
            continue
        _, _, first, last, _, radius, points = paths[key]
        start = unit(difference(points[1], points[0]))
        end = unit(difference(points[-1], points[-2]))
        if [first, last] != [a, b] or radius != route["bend_radius_mm"]:
            raise ValueError("Cable endpoints or radius changed")
        ends = dict(zip([a, b], route["endpoints_xyz"], strict=True))
        length = route["centreline_mm"]
        tests = []
        for step in [{"index": 0, "action": "Installed"}]+steps:
            action = step["action"]
            if action == "RemoveCore" and {a, b}.intersection(step["members"]):
                if not {key, a, b} <= set(step["members"]):
                    raise ValueError("Moving an incomplete connected lead")
                break
            if action == "RemoveScreen":
                continue
            if action.startswith("Remove") and action != "RemoveCore":
                if set(fit["service_checks"][action]["moving"]).intersection(ends):
                    break  # Unmodelled module terminal must be disconnected before removal.
                continue
            if step["index"]:
                if action == "AdvanceScreen":
                    moving = set(step["members"]).intersection(ends)
                else:
                    moving = {action.removeprefix("Pull").removeprefix("Shift")}.intersection(ends)
                if not moving:
                    continue
                for plug in moving:
                    ends[plug] = [u+v for u, v in zip(ends[plug], step["delta_xyz"], strict=True)]
            delta = difference(ends[b], ends[a])
            lower, direction = necessary_length(delta, start, end, radius)
            tests.append({"step": step["index"], "chord_mm": round(hypot(*delta), 5),
                          "lower_bound_mm": round(lower, 5), "projection": [round(v, 9) for v in direction]})
        worst = max(tests, key=lambda r: r["lower_bound_mm"])
        results[key] = {"centreline_mm": length, "radius_mm": radius,
                        "max_chord_mm": max(t["chord_mm"] for t in tests),
                        "worst_step": worst["step"], "lower_bound_mm": worst["lower_bound_mm"],
                        "minimum_shortfall_mm": round(max(0, worst["lower_bound_mm"]-length), 5),
                        "evaluated_stops": tests}
    return results


def verify_plugs(data, fit, geometry):
    log = read(data/"plugs.json")
    require(log["fcstd_sha256"] == geometry["fcstd_sha256"] and log["fit_sha256"] == geometry["fit_sha256"]
            and log["joints_sha256"] == digest(data/"joints.json")
            and log["script_sha256"] == digest(Path(__file__).with_name("audit_layout_plugs.py")),
            "Stale unplugging study")
    plugs = read(data/"access.json")["plug_stroke"]
    paths = read(data/"routes.json")["routes"]
    controls = log["controls"]
    blocked = {k: len(v["intersections_mm3"]) for k, v in controls["blocked"].items()}
    require(controls["pull_pairs"] == 55 and controls["parked_pairs"] == 70
            and controls["minimum_pair_gap_mm"] == 3.8 and controls["flex_upper_limit_if_driver_fixed_mm"] == 3.46482
            and blocked == {"RemoveStorage": 1, "RemoveBatteryLift": 1, "RemoveRightForward": 8,
                            "RemovePowerForward": 3, "RemoveDacForward": 1}, "Lost parked plug obstruction")
    front = controls["front"]
    require(front.keys() == plugs.keys() and sum(r["minimum_extra_mm"] > 0 for r in front.values()) == 6
            and all(r["frozen_wire_intersection_mm3"] > 0 and r["after_body_gap_mm"] > 0 for r in front.values())
            and {k for k, r in front.items() if r["before_body"]["intersections_mm3"]}
            == {"HubUpPlug", "HubDrivePlug"}, "Changed front withdrawal")
    checks = fit["service_checks"]
    carried = {"StoragePlug", "HubStoragePlug", "PiUsbPlug", "HubUpPlug"}
    core = carried | {"StorageLink", "HubLink", "Ssk", "UsbHub"} | set(checks["RemoveComputer"]["moving"])
    screen = {"FlexLink", "DriverPcb", "DriverTop", "ScreenPanel210x160x2", "BackFlex"}
    groups = {"RemoveCore": (core, -150), "RemoveScreen": (screen, -85),
              "AdvanceScreen": (screen | {"MiniHdmiPlug", "DisplayPowerPlug"}, -30)}
    for key, count, gap in (("separate", 44, 1.5), ("together", 34, 3.0)):
        case = log[key]
        steps = case["steps"]
        plugs_out = {r["action"][4:] for r in steps if r["action"].startswith("Pull")}
        together = key == "together"
        require(len(steps) == count and plugs_out == set(case["parked_at_end"])
                and set(case["carried_while_connected"]) == (carried if together else set())
                and plugs_out == plugs.keys()-set(case["carried_while_connected"]), "Incomplete plug accounting")
        completed, removed, parked = set(), set(), {}
        for index, step in enumerate(steps, 1):
            action = step["action"]
            require(step["index"] == index and step["spare_gap_mm"] >= 2, "Changed sequence or spare gap")
            if action in groups:
                members, y = groups[action]
                require(together and set(step["members"]) == step["part_checks"].keys() == members
                        and step["delta_xyz"] == [0, y, 0], "Wrong moving group")
                if action == "AdvanceScreen":
                    require(index == 2 and "RemoveWindow" in completed, "Front frame still installed")
                    removed.update(("VideoLink", "DriverPower"))
                elif action == "RemoveScreen":
                    require(index == 5 and parked.keys() == {"MiniHdmiPlug", "DisplayPowerPlug"},
                            "Screen connectors still installed")
                    completed.update(["RemoveFront", "RemoveDisplayDriver"])
                elif action == "RemoveCore":
                    require(index == 16 and {"RemoveDisplayDriver", "RemoveOptical"} <= completed,
                            "Missing core prerequisites")
                    removed.add("HubPower")
                    completed.update(["RemoveComputer", "RemoveStorage", "RemoveHub"])
                require(step["removed_before"] == sorted(removed) and step["parked_boxes"] == parked
                        and not members.intersection(removed | parked.keys()), "Unexpected service omission")
                if action != "AdvanceScreen":
                    removed.update(members)
                if "FlexLink" in members:
                    proof = step["part_checks"]["FlexLink"]["segmented"]
                    require(len(proof["slice_boxes"]) == 9 and proof["full_volume_mm3"] ==
                            proof["slice_volume_mm3"] == 318.07985, "Missing ribbon section")
            elif action.startswith("Shift"):
                require("Pull"+action[5:] in completed, "Plug moved before release")
                plug = action[5:]
                expected = [round(v + step["delta_xyz"][i % 3], 5) for i, v in enumerate(parked[plug])]
                require(step["end_box"] == expected, f"Changed plug translation {plug}")
                parked[plug] = expected
            else:
                require(action not in completed and checks[action]["path_without_assumed_skin_removal"]
                        and set(checks[action]["requires"]) <= completed, "Invalid removal order")
                removed.update(set(checks[action]["disconnect"])-plugs.keys())
                require(set(checks[action]["release"]) <= removed | parked.keys(), "Missing released part")
                if action.startswith("Pull"):
                    require(step["delta_xyz"] == plugs[action[4:]], "Changed pull stroke")
                    parked[action[4:]] = step["end_box"]
                else:
                    removed.update(checks[action]["moving"])
                completed.add(action)
            allowed = checks[action]["after_release"]["touching"] if action in checks else []
            for row in [step, *step.get("part_checks", {}).values()]:
                require(set(row["fixed"]["touching"]) <= set(allowed)
                        and not row["fixed"]["intersections_mm3"] and row["fixed"]["gap_mm"] >= .5
                        and not row["other_plugs"]["intersections_mm3"] and not row["other_plugs"]["touching"]
                        and row["other_plugs"].get("gap_mm", gap) >= gap and row["spare_gap_mm"] >= 2,
                        "Blocked removal or parking path")
        valid = {k for k, q in checks.items() if q["path_without_assumed_skin_removal"]}
        require(completed == valid-{"Pull"+n for n in case["carried_while_connected"]}
                and case["minimum_spare_gap_mm"] == min(s["spare_gap_mm"] for s in steps) == 2
                and case["minimum_parked_gap_mm"] == min(s["other_plugs"].get("gap_mm", 1e6) for s in steps) == gap,
                "Incomplete service path or wrong gap")
        limits = evaluate(steps, fit, paths, set(plugs))
        require(limits == case["length_tests"] and len(limits) == 7
                and {k for k, v in limits.items() if v["minimum_shortfall_mm"] > 0}
                == (set() if together else {"StorageLink", "HubLink"}), "Changed lead length evidence")
    return {"blocked_if_left_in_place": len(blocked), "combined_steps": len(log["together"]["steps"]),
            "connected_plugs_in_core": len(carried), "flexible_motion_verified": False}
