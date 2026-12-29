"""Parametric hardware envelopes in the unchanged reference frame of the Drone screen."""

from itertools import product

import Part

from layout_geometry import Item, V, block, bounds, box, valid

PLUG_COLOR = "394c61"


def display(p, plugs):
    x, y, z = p["origin"]
    w, h = p["user_xz"]
    t = p["estimated_y"]
    base = p["trial_substrate"]
    video, power = p["trial_port_z_from_bottom"]
    parts = {
        "DriverPcb": Item("显示驱动板 · 板框", block(x, y+t-base, z, x+w, y+t, z+h),
                          "display", "269465", "user/trial"),
        "DriverTop": Item("驱动板 · 元件高度估计", box((x, y, z), (w, t-base, h)),
                          "display", "74cba0", "estimate"),
    }
    for name, desc, offset, half in (("MiniHdmiPlug", "驱动板 mini-HDMI 插头", video, 7),
                                     ("DisplayPowerPlug", "驱动板供电插头", power, 5)):
        plug = block(x+w, y+t/2-3.8, z+offset-half, x+w+plugs["driver_both_length"],
                     y+t/2+3.8, z+offset+half)
        parts[name] = Item(desc, plug, "plugs", PLUG_COLOR, "trial")
    return parts


def pi_board(p, plugs):
    """Local nominal u, v and component height point along +X, +Z and -Y."""
    x, y, z = p["component_plane_origin"]
    w, h = p["official_board_uv"]
    t = p["trial_board_thickness"]
    board = box((x, y, z), (w, t, h))
    board = board.makeFillet(p["corner_radius"],
                             [e for e in board.Edges if e.BoundBox.YLength > t/2])
    u0, v0 = p["first_hole_uv"]
    du, dv = p["hole_pitch_uv"]
    for u, v in product((u0, u0+du), (v0, v0+dv)):
        drill = Part.makeCylinder(p["hole_diameter"]/2, t+2, V(x+u, y-1, z+v), V(0, 1, 0))
        board = board.cut(drill)
    parts = {"PiBoard": Item("树莓派 4B · 板框与四孔", board, "pi", "26925e", "nominal/trial")}
    reverse = box((x, y+t, z), (w, p["trial_reverse_depth"], h))
    parts["PiBack"] = Item("主板背面净空", reverse, "pi", "78b394", "reserve")

    def top(name, label, origin_uv, size_uv, depth, color="bcc6ce"):
        u, v = origin_uv
        width, height = size_uv
        shape = box((x+u, y-depth, z+v), (width, depth, height))
        parts[name] = Item(label, shape, "pi", color, "nominal/trial")

    usb2, usb3, ethernet = p["usb2_usb3_ethernet_v"]
    power, hdmi, second = p["usb_c_and_hdmi_u"]
    top("PiUsb2", "主板 USB 2 双层座", (66, usb2-7.25), (22, 14.5), 16)
    top("PiUsb3", "主板 USB 3 双层座", (66, usb3-7.25), (22, 14.5), 16, "4684ba")
    top("PiNetwork", "主板网口", (66, ethernet-8), (22, 16), 13.5)
    top("PiGpio", "主板排针", (7, 50), (51, 5), 8.5, "343d43")
    top("PiC", "主板供电座", (power-4.5, -1.5), (9, 8), 3.2)
    top("PiHdmiA", "主板 micro-HDMI 主口", (hdmi-3.5, -1.5), (7, 8), 3)
    top("PiHdmiB", "主板 micro-HDMI 次口", (second-3.5, -1.5), (7, 8), 3)
    top("PiJack", "主板音频座", (50, -2), (6, 14), 6, "414650")
    u, v, cw, ch, cd = p["trial_cooler_uv_width_height_depth"]
    top("PiCooler", "主板散热预留", (u, v), (cw, ch), cd, "528eac")
    # Keep the remaining board surface occupied even where connectors are unknown.
    reserve = box((x, y-6, z), (w, 6, h))
    for part in parts.values():
        if part.shape.BoundBox.YMin < y:
            reserve = reserve.cut(part.shape)
    parts["PiTop"] = Item("主板其余元件预留", reserve, "pi", "56ab82", "reserve")

    for key, label, centre, length in (
            ("PiPowerPlug", "主板 USB-C 电源插头", power, plugs["pi_power_length"]),
            ("PiVideoPlug", "主板 micro-HDMI 插头", hdmi, plugs["pi_video_length"])):
        plug = block(x+centre-5.5, y-6, z-1.5-length, x+centre+5.5, y+2, z-1.5)
        parts[key] = Item(label, plug, "plugs", PLUG_COLOR, "trial")
    for key, label, v in (("PiUsbPlug", "USB 3 集线器上行", usb3), ("PiAudioPlug", "USB 2 音频", usb2)):
        plug = box((x+88, y-16, z+v-7), (plugs["pi_usb_length"], 8, 14))
        parts[key] = Item("主板 "+label+"插头", plug, "plugs", PLUG_COLOR, "trial")
    return parts


def storage_and_hub(p, hub, plugs):
    x, y, z = p["origin"]
    length, depth, height = p["user_xyz"]
    ssk = box((x, y, z), (length, depth, height))
    result = {"Ssk": Item("SSK 带壳存储", ssk, "storage", "427cac", "user")}
    ymid = y + depth/2
    plug = box((x+length, ymid-4, p["trial_port_z"]-7), (plugs["storage_length"], 8, 14))
    result["StoragePlug"] = Item("存储插头", plug, "plugs", PLUG_COLOR, "trial")
    left, _, base, right, back, _ = bounds(hub)
    xmid = (left+right)/2
    for key, label, h in zip(("HubUpPlug", "HubDrivePlug"), ("上行", "光驱"),
                             plugs["hub_usb_upper_lower_z"], strict=True):
        shape = box((xmid-7.5, back, h-4), (15, plugs["hub_rear_length"], 8))
        result[key] = Item(f"集线器{label}插头", shape, "plugs", PLUG_COLOR, "trial")
    length = plugs["hub_bottom_length"]
    bottom = box((xmid-7.5, ymid-4, base-length), (15, 8, length))
    result["HubStoragePlug"] = Item("集线器存储插头", bottom, "plugs", PLUG_COLOR, "trial")
    return result


def optical_extras(body, overall, p):
    x0, y0, z0, x1, y1, z1 = bounds(body)
    end = z1 - overall
    pad = p["adapter_extra_y"]/2
    split = p["adapter_edge_x"]
    # Fill the full strip to the far reading. Only the right portion represents
    # a possible lead exit. Neither sub-volume is a measured adapter dimension.
    strip = block(x0, y0-pad, end, split, y1+pad, z0)
    out = block(split, y0-pad, end, x1, y1+pad, z0)
    width, depth = p["lug_width_depth"]
    lo, hi = p["lug_z"]
    mid = (y0+y1)/2
    ears = Part.makeCompound([box((x, mid-depth/2, lo), (width, depth, hi-lo))
                              for x in (x0-width, x1)])
    return {
        "AdapterMargin": Item("组合读数 · 全宽余量", strip, "optical", "b6bac6", "photo/trial"),
        "AdapterEnd": Item("组合读数 · 右侧出线假设", out, "optical", "414955", "photo/trial"),
        "DriveLugs": Item("光驱固定耳余量 · 待测", ears, "optical", "d0aa70", "reserve"),
    }


def hardware(p, interface_params, items):
    if p["units"] != "mm":
        raise ValueError("Expected hardware measurements in mm")
    parts = {key: Item(f"{title} · 空间预算", box(origin, size), group, color, "reserve")
             for key, (title, group, color, origin, size) in p["reserves"].items()}
    windows = p["speaker_windows_trial"]
    a, b = windows["abs_x_span"]
    y0, y1 = windows["y_span"]
    z0, z1 = windows["z_span"]
    for side, label, start, end in (("Left", "左", -b, -a), ("Right", "右", a, b)):
        parts[side+"Space"] = Item(f"{label}声道可用区试块 · 非箱体尺寸",
                                   block(start, y0, z0, end, y1, z1),
                                   "audio", "b07ab8", "reserve")
    plugs = p["trial_plugs"]
    x, y, z = bounds(parts["Dac"].shape)[:3]
    dx, dz = plugs["dac_front_offset_xz"]
    w, d, h = plugs["dac_front_size"]
    dac_plug = box((x+dx-w/2, y-d, z+dz-h/2), (w, d, h))
    parts["DacPlug"] = Item("独立 DAC 数据插头", dac_plug, "plugs", PLUG_COLOR, "trial")
    parts.update(display(p["driver"], plugs))
    parts.update(pi_board(p["pi"], plugs))
    parts.update(storage_and_hub(p["storage"], parts["UsbHub"].shape, plugs))
    overall = interface_params["optical"]["photo_overall_z_recheck"]
    parts.update(optical_extras(items["Drive"].shape, overall, p["optical_trial"]))
    for key, item in parts.items():
        valid(key, item.shape)
    return parts
