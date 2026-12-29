"""Saved part names and visibility for the review assembly."""

from layout_geometry import DISC, PANEL, WOOFER

MODEL = "vintrox-layout.FCStd"
STEP = "vintrox-layout-parts.step"
GROUPS = {
    "panel": "实测平面屏",
    "display": "屏背排线板与独立驱动板",
    "optical": "光驱、组合读数与固定耳预留",
    "pi": "树莓派 4B 与散热预留",
    "storage": "带壳存储",
    "usb": "有源集线器预留",
    "audio": "左右可用区与喷口低音预留",
    "sound": "音频处理与功放预留",
    "power": "供电与低位电池预留",
    "rear": "背部接口通道",
    "plugs": "内部插头假设",
    "wires": "线束与排线占位",
    "base": "底盘与原四支柱",
    "trial": "局部退让候选 · 半透明",
    "shell": "其余外观与屏幕图案",
    "original": "原壳对照 · 与候选互斥",
    "motion": "进退盘与捏取空间",
    "access": "后部插拔路径",
    "passage": "侧向出声通道试探",
    "space": "剩余空间试块",
    "pull": "内部拔插扫掠",
    "service": "拆卸试姿 · 逐件查看",
    "diagnosis": "受阻方案 · 逐件查看",
}
HIDDEN = {"panel", "shell", "original", "motion", "access", "passage", "space",
          "pull", "service", "diagnosis"}
BASIS = {
    "user": "用户提供本体尺寸，位置及方向为试放",
    "user/inferred": "用户口述与推导高度，板背间距待测",
    "user/trial": "用户提供长宽，板层为假设",
    "photo": "照片局部读数，型号、固定耳及方向待核",
    "photo/trial": "组合照片读数与试放，未单独测转接器",
    "nominal/trial": "官方名义输入，厚度、端口外形与姿态含假设",
    "estimate": "按估计厚度留空，最高元件待测",
    "reserve": "空间预算，器件和安装条件待确认",
    "listing": "商品整组外接框，未按单箱解释",
    "trial": "几何试验，尺寸与可用性待验证",
}


def group_id(name):
    return "Layout_" + name


def group_label(name):
    return f"{list(GROUPS).index(name)+1:02d}  {GROUPS[name]}"


def candidate(name):
    return "Trial_" + name


def membership(source, layout):
    groups = {key: [] for key in GROUPS}
    for name in source:
        if name in (PANEL, WOOFER):
            continue
        if name == DISC:
            group = "diagnosis"
        elif name in layout.changes:
            group = "original"
        elif name.startswith("Support") or name in ("CentralSupportSeat", "BottomChassis", "ClosedBellyPan"):
            group = "base"
        else:
            group = "shell"
        groups[group].append(name)
    for name, item in layout.items.items():
        groups["panel" if name == PANEL else item.group].append(name)
    groups["trial"] = [candidate(n) for n in layout.changes]
    return groups


def exchange(layout):
    return list(layout.installed()) + [candidate(n) for n in layout.changes]


def transparency(group, name):
    if group == "trial":
        return 20 if name == candidate("TopSlotTrim") else 84
    if group == "audio":
        return 48
    if group in ("motion", "access", "service", "pull", "space", "diagnosis", "passage"):
        return 60
    if name in ("PiBack", "PiTop", "DriverTop", "DriveLugs", "AdapterMargin"):
        return 45
    return 0
