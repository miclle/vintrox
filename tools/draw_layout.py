"""Annotate saved CAD sections and registered Cycles images without distorting either."""

import argparse
from functools import lru_cache
import hashlib
import json
from math import hypot
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PAPER = "#f6f5f0"
INK = "#192f36"
TEXT = "#425961"
FAINT = "#b9c5c3"
TEAL = "#08766d"
RUST = "#b64b2a"
VIOLET = "#784a86"
BLUE = "#245e90"
WHITE = "#ffffff"
FONT_DIR = Path("/System/Library/AssetsV2/com_apple_MobileAsset_Font8")
AA = 2


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=100)
def font(size, weight):
    path = os.environ.get("LAYOUT_FONT")
    if path:
        return ImageFont.truetype(path, size*AA)
    path = next(FONT_DIR.glob("*/AssetData/PingFang.ttc"), None)
    if path is not None:
        return ImageFont.truetype(str(path), size*AA, index=(3, 7, 11)[weight])
    raise FileNotFoundError("Set LAYOUT_FONT to a local Chinese TTF or OTF font")


def mul(p):
    return tuple(round(x*AA) for x in p)


def read(p):
    return json.loads(p.read_text())


def rgb(color):
    return tuple(bytes.fromhex(color[1:])) if isinstance(color, str) else tuple(color)


class Page:
    def __init__(self, number, title, subtitle, height=1480):
        self.h = height
        self.image = Image.new("RGB", mul((2400, height)), PAPER)
        self.d = ImageDraw.Draw(self.image)
        self.rect(88, 57, 103, 87, RUST)
        self.text(119, 72, "VINTROX    /    ONE", 28, INK, 2)
        self.text(2313, 72, f"内部布局研究       {number:02d}   /   06", 26, TEXT, 1, "rm")
        self.line([(88, 110), (2312, 110)], FAINT, 1.5)
        self.text(84, 180, title, 60, INK, 2)
        self.text(2312, 187, subtitle, 28, TEXT, 0, "rm")

    def rect(self, x0, y0, x1, y1, color):
        self.d.rectangle(mul((x0, y0, x1, y1)), fill=color)

    def text(self, x, y, text, size=26, color=INK, weight=1, anchor="lm", halo=None):
        f = font(size, weight)
        box = self.d.textbbox(mul((x, y)), text, font=f, anchor=anchor)
        if min(box[:2]) < 0 or box[2] > self.image.width or box[3] > self.image.height:
            raise ValueError(f"Text outside sheet: {text}")
        self.d.text(mul((x, y)), text, fill=color, font=f, anchor=anchor,
                    stroke_width=AA*3 if halo else 0, stroke_fill=halo or color)

    def line(self, points, color=TEXT, width=2):
        self.d.line([mul(p) for p in points], fill=color, width=max(1, round(width*AA)), joint="curve")

    def tip(self, a, b, color, length):
        dx, dy = b[0]-a[0], b[1]-a[1]
        norm = hypot(dx, dy)
        dx, dy = dx*length/norm, dy*length/norm
        self.d.polygon([mul(b), mul((b[0]-dx+dy*.43, b[1]-dy-dx*.43)),
                        mul((b[0]-dx-dy*.43, b[1]-dy+dx*.43))], fill=color)

    def arrow(self, points, color=TEAL, width=4, both=False, length=15):
        self.line(points, color, width)
        self.tip(points[-2], points[-1], color, length)
        if both:
            self.tip(points[1], points[0], color, length)

    def dot(self, p, radius=7, color=TEAL):
        x, y = p
        self.d.ellipse(mul((x-radius, y-radius, x+radius, y+radius)), fill=color, outline=PAPER, width=2*AA)

    def note(self, pin, textpos, title, detail="", side="left", color=TEAL):
        x, y = textpos
        sign = 1 if side == "left" else -1
        anchor = "rm" if sign == 1 else "lm"
        end = x + sign*15, y
        elbow = end[0]+sign*33, y
        self.line([pin, elbow, end], PAPER, 5)
        self.line([pin, elbow, end], color, 2.2)
        self.dot(pin, 8, color)
        self.text(x, y-1, title, 29, INK, 2, anchor, PAPER)
        if detail:
            self.text(x, y+39, detail, 22, TEXT, 0, anchor, PAPER)

    def cap(self, x, y, code, title):
        self.text(x, y, code, 25, RUST, 2)
        self.text(x+52, y, title, 31, INK, 2)

    def bottom(self, note):
        self.line([(88, self.h-101), (2312, self.h-101)], FAINT, 1.5)
        self.text(88, self.h-55, note, 25, TEXT, 0)
        self.text(2312, self.h-55, "单位  mm       /       布局候选，未试装", 23, TEAL, 1, "rm")

    def save(self, path):
        self.image.resize((2400, self.h), Image.Resampling.LANCZOS).save(path, optimize=True)

    def render(self, key, x, y, size, opacity=1, crop=None):
        data = render["renders"][key]
        im = Image.open(work/(key+".png")).convert("RGBA")
        if crop:
            a, b, c, d = crop
            im = im.crop(tuple(round(v*im.width) for v in (a, b, c, d)))
        dx, dy = size, size*im.height/im.width
        im = im.resize(mul((dx, dy)), Image.Resampling.LANCZOS)
        mask = im.getchannel("A")
        if opacity < 1:
            mask = mask.point(lambda v: round(v*opacity))
        self.image.paste(im, mul((x-dx/2, y-dy/2)), mask)
        direction, origin, span = data["view"]
        view = np.array(direction)
        view = view/np.linalg.norm(view)
        right = np.cross([0, 0, 1], view)
        right = right/np.linalg.norm(right)
        axes = np.array([right, -np.cross(view, right)])
        return lambda v: (axes@(np.array(v)-origin))*(size/span)+[x, y]

    def shadow(self, x, y, w, h):
        mask = Image.new("L", mul((w, h)))
        ImageDraw.Draw(mask).ellipse(mul((w*.12, h*.23, w*.88, h*.77)), fill=54)
        mask = mask.filter(ImageFilter.GaussianBlur(h*AA*.17))
        self.image.paste(INK, mul((x-w/2, y-h/2, x+w/2, y+h/2)), mask)


def overview():
    page = Page(1, "内部布局候选", "平面屏与四支柱保留原位    /    局部开口单独试验")
    page.line([(960, 269), (960, 1322)], FAINT, 1.5)
    page.cap(90, 286, "A", "合壳视图")
    page.cap(1034, 286, "B", "隐藏前屏与右侧外壳")
    page.shadow(537, 1260, 692, 130)
    page.render("closed", 513, 820, 1054)
    page.shadow(1656, 1260, 696, 130)
    xy = page.render("opened", 1665, 820, 1054)
    page.render("closed", 1665, 820, 1054, .13)
    page.note(xy((0, 74.7, 242)), (1252, 531), "顶部进碟", "照片读数试放")
    page.note(xy((-43, 8, 191)), (1244, 727), "显示驱动板", "厚度暂取 5")
    page.note(xy((-31, 19, 116)), (1244, 920), "SSK 存储", "按带壳尺寸")
    page.note(xy((79, 20, 181)), (2078, 555), "有源集线器", "机型待选", "right")
    page.note(xy((90, 130, 155)), (2120, 771), "侧声道预留", "单箱待测", "right", VIOLET)
    page.note(xy((46, 45, 69)), (2074, 988), "低位电池", "仅预留空间", "right", BLUE)
    page.bottom("两图同相机、同一装配位置。右图淡叠合壳轮廓，隐藏遮挡件以查看内部。")
    page.save(output/"overview.png")


def circuits():
    page = Page(2, "内部线束与后部接口", "21 条三维路径    /    11 个内部插头    /    3 条后部插拔路径", 1630)
    page.cap(90, 279, "A", "从右前方看主板与线束")
    page.cap(1255, 279, "B", "从左后方看音频与供电区")
    xy = page.render("looms", 605, 809, 1050)
    page.render("core", 605, 809, 1050, .16)
    back = page.render("back", 1806, 809, 1050)
    page.note(xy((-88, 85, 217)), (285, 385), "USB 数字音频", "距左封板 2.10", color=VIOLET)
    page.note(xy((-24, 29, 195)), (213, 622), "Pi 4B", "散热区暂定")
    page.note(xy((-81, 7, 191)), (315, 874), "屏背排线", "", "right", RUST)
    page.note(xy((5, 50, 123)), (362, 1189), "视频线", "中心线长约 184")
    page.note(xy((79, 25.5, 127)), (841, 1192), "存储连接", "接口方向待测", "right")
    page.note(back((71, 251, 209)), (1425, 448), "单一 USB-C", "穿壳通道")
    page.note(back((-71, 249, 217)), (1670, 378), "RCA 左右输出", "插头间隙 2.4", "left", RUST)
    page.note(back((-67, 181, 222)), (2080, 472), "独立 DAC", "位置假设", "right", VIOLET)
    page.note(back((0, 216, 130)), (1518, 1167), "后下方低音", "沿原轴预留 Ø88 × 40", color=RUST)
    page.note(back((-90, 140, 121)), (2070, 1169), "侧向声道", "左右尺寸均待测", "right", VIOLET)
    page.line([(88, 1325), (2312, 1325)], FAINT, 1)
    for i, (name, color) in enumerate((("排线", "#d79a2e"), ("视频与外设", "#239aad"),
                                       ("供电", "#df7131"), ("音频信号", "#ac85cf"), ("扬声器双线", "#c75179"))):
        x = 90+i*255
        page.rect(x, 1394, x+50, 1403, color)
        page.text(x+68, 1398, name, 24)
    page.text(2312, 1395, "左图淡叠遮挡件。各色线缆表示空间需求，线长未含维修余量。", 24, TEXT, 0, "rm")
    page.bottom("底部深蓝色为电池预留区。后部两路 RCA 均由线路信号区引出，左右声道和低音各自走线。")
    page.save(output/"wiring.png")


class Section:
    """Map planar OCCT contours to a clipped, uniform-scale drawing."""
    def __init__(self, page, name, region, centre, scale):
        self.page, self.name = page, name
        x0, y0, x1, y1 = region
        self.clip = mul(region)
        self.left = (x0+x1)/2 - centre[0]*scale
        self.base = (y0+y1)/2 + centre[1]*scale
        self.scale = scale
        self.contours = slices["sections"][name]

    def xy(self, x, y):
        return self.left+x*self.scale, self.base-y*self.scale

    def layer(self, key, fill=None, opacity=1, stroke=None, width=1):
        group = parts[key]["group"]
        if fill is None:
            fill = "#b8c5c6" if group in ("trial", "shell", "base") else parts[key]["rgb"]
        if stroke is None:
            stroke = "#64787c" if group in ("trial", "shell", "base") else "#233d47"
        for face in self.contours[key]:
            polygons = [[mul(self.xy(*point)) for point in wire] for wire in face]
            outline = polygons[0]
            x, y = zip(*outline)
            margin = AA*width+2
            left = max(min(x)-margin, self.clip[0])
            top = max(min(y)-margin, self.clip[1])
            right = min(max(x)+margin, self.clip[2])
            bottom = min(max(y)+margin, self.clip[3])
            if right <= left or bottom <= top:
                continue
            tile = Image.new("RGBA", (right-left, bottom-top))
            draw = ImageDraw.Draw(tile)
            for i, poly in enumerate(polygons):
                local = [(u-left, v-top) for u, v in poly]
                draw.polygon(local, fill=(*rgb(fill), round(opacity*255)) if not i else (0, 0, 0, 0))
                draw.line(local+[local[0]], fill=stroke, width=width*AA, joint="curve")
            self.page.image.paste(tile, (left, top), tile)

    def body(self, omit=()):
        # The fit scene uses the source keys even when a trial solid replaces
        # the source. The saved assembly keeps both with distinct names.
        omit = set(omit)
        static = {k for k in self.contours if parts[k]["group"] not in (
            "original", "service", "pull", "access", "diagnosis", "passage", "motion", "space")
            and k.removeprefix("Trial_") not in omit}
        for key in sorted(static, key=lambda k: (parts[k]["group"] not in ("base", "trial", "shell"),
                                                  parts[k]["group"] == "wires", k)):
            self.layer(key)
        return self

    def tag(self, pt, caption, size=24, color=WHITE):
        self.page.text(*self.xy(*pt), caption, size, color, 2, "mm")

    def dimension(self, p, q, shift, caption, color=TEXT, text_shift=-21):
        a, b = self.xy(*p), self.xy(*q)
        y = a[1]+shift
        for x in (a[0], b[0]):
            self.page.line([(x, a[1]), (x, y+(6 if shift > 0 else -6))], color, 1)
        self.page.arrow([(a[0], y), (b[0], y)], color, 2, True, 10)
        self.page.text((a[0]+b[0])/2, y+text_shift, caption, 23, color, 2, "mm", PAPER)


def sections():
    page = Page(3, "四个位置的实体剖面", "灰色为外观结构，彩色为硬件和空间预算    /    切面之间独立取景", 2240)
    page.line([(1200, 260), (1200, 2084)], FAINT, 1)
    page.line([(88, 1133), (2312, 1133)], FAINT, 1)
    page.cap(88, 288, "A", "中央纵剖    X = 0")
    page.cap(1260, 288, "B", "左右声道    Y = 125")
    page.cap(88, 1205, "C", "光驱与存储    Z = 150")
    page.cap(1260, 1205, "D", "主板与排线    Z = 188")
    for x in (1128, 2305):
        page.text(x, 1205, "后侧在上", 25, TEXT, 0, "rm")
    a = Section(page, "centre", (90, 342, 1140, 1028), (105, 171), 2.14).body()
    page.note(a.xy(0, 193), (246, 604), "平面屏", "正面朝左")
    page.note(a.xy(25, 121), (276, 831), "带壳存储", "厚 13", color=BLUE)
    page.note(a.xy(80, 235), (390, 402), "光驱", "暂按槽口向上")
    page.note(a.xy(203, 142), (964, 808), "低音预留", "Ø88 × 40", "right", RUST)
    a.tag((82, 74), "电池区", 21)
    page.text(88, 1070, "屏幕、驱动板、主板、光驱沿前后方向分层。低音线穿过背封板。", 25, TEXT, 0)
    b = Section(page, "cross", (1250, 342, 2312, 1028), (0, 150), 2.73).body()
    b.tag((-53, 228), "左右功放", 22)
    b.tag((52, 226), "电源区", 22)
    b.tag((-72, 151), "左", 28)
    b.tag((72, 151), "右", 28)
    b.dimension((-90, 94), (-54, 94), 46, "36", VIOLET)
    b.dimension((54, 94), (90, 94), 46, "36", VIOLET)
    page.text(1260, 1070, "两侧试块各 36 × 71 × 117。单箱尺寸、出声面和能否拆分均待测。", 25, TEXT, 0)
    c = Section(page, "plan", (88, 1255, 1150, 2010), (0, 118), 2.55).body()
    page.note(c.xy(-73, 138), (235, 1466), "左声道", "容量试块", color=VIOLET)
    page.note(c.xy(42, 80), (927, 1764), "光驱", "两端留耳位", "right")
    page.note(c.xy(-40, 25), (283, 1875), "SSK", "长 131.5", color=BLUE)
    c.tag((0, 216), "低音", 24)
    page.text(88, 2064, "试块向内加深到 |X| = 50 时碰喷口，向外延到 |X| = 94 时碰侧封板。", 25, TEXT, 0)
    d = Section(page, "upper", (1250, 1255, 2312, 2010), (0, 118), 2.55).body()
    page.note(d.xy(-82, 6), (1438, 1915), "排线", "弯折待核", color=RUST)
    page.note(d.xy(0, 52), (1405, 1760), "主板", "Pi 4B")
    page.note(d.xy(78, 28), (2128, 1852), "集线器", "有源候选", "right")
    page.note(d.xy(2, 80), (1712, 1550), "光驱", "")
    page.text(1260, 2064, "左侧排线向内过渡。主板 USB 插头经弯线连到右前方的集线器。", 25, TEXT, 0)
    page.bottom("按保存实体与平面求交。未画支架、紧固件或内部风道，空白处仍可能需要走线和检修空间。")
    page.save(output/"sections.png")


def disc():
    page = Page(4, "开口与插拔边界", "沿用原槽中心 Y = 80    /    槽口、导向与插头均待实测", 1670)
    page.line([(1240, 261), (1240, 1505)], FAINT, 1.5)
    page.cap(88, 280, "A", "原饰框与光盘扫掠")
    page.text(1140, 280, "俯视剖面  Z = 268.9", 23, TEXT, 0, "rm")
    old = Section(page, "mouth", (88, 337, 1170, 652), (0, 74), 7.5)
    old.layer("TopSlotTrim", "#9caeb0")
    old.layer("OldDiscPath", RUST, 1, RUST)
    old.layer("DiscOutside", RUST, .85, RUST)
    old.dimension((-52.08, 82.5), (52.08, 82.5), -57, "原开口 104.16", RUST)
    page.arrow([old.xy(65, 63.6), old.xy(65, 80)], RUST, 2, True, 12)
    page.text(*old.xy(63, 68.8), "16.4", 22, RUST, 2, "rm")
    page.text(*old.xy(0, 58), "原盘中心   Y = 63.6", 22, RUST, 1, "mm")
    page.text(88, 683, "两条红线为原位置与对准后的光盘路径。即使对准，盘缘仍碰顶罩与饰框。", 25, TEXT, 0)
    page.line([(88, 740), (1169, 740)], FAINT, 1)
    page.cap(88, 801, "B", "局部试扩后的通道")
    page.text(1140, 801, "同一剖面及比例", 23, TEXT, 0, "rm")
    slot = Section(page, "mouth", (88, 855, 1170, 1137), (0, 80), 7.5)
    slot.layer("Trial_TopSlotTrim", "#79928e")
    slot.layer("DiscOutside", TEAL, 1, TEAL)
    slot.dimension((-62, 82.5), (62, 82.5), -67, "候选开口 124", TEAL)
    slot.dimension((-60, 79.4), (60, 79.4), 87, "光盘 Ø120", TEAL, 22)
    for i, (figure, desc) in enumerate((("2.0", "左右单边余量"), ("1.9", "前后单边余量"),
                                      ("≥ 30", "机芯口退盘露出假设"))):
        x = 233+382*i
        page.text(x, 1244, figure, 56, TEAL, 2, "mm")
        page.text(x, 1307, desc, 25, TEXT, 1, "mm")
    page.text(89, 1410, "饰框顶面比暂定机芯口高 10。按手指避让 5、捏取 15 估算，", 27, INK, 1)
    page.text(89, 1458, "光盘需高出饰框至少 20。实际露出量、盘缘偏摆和刮擦风险待测。", 27, INK, 1)
    page.cap(1310, 280, "C", "进碟口与检修盖")
    page.render("entry", 1809, 582, 995, crop=(0, .105, 1, .615))
    page.text(1311, 895, "盘与握把及其包覆件相距约 51.29。前后偏移 2 就会碰壳。", 25, TEXT, 0)
    page.cap(1310, 993, "D", "后部接口位置假设")
    page.render("sockets", 1809, 1230, 995, crop=(0, .288, 1, .664))
    page.text(1311, 1470, "背视左侧为单一电源通道。右侧为红白 RCA 线路输出通道。", 25, TEXT, 0)
    page.bottom("照片读数与实物进碟边的对应关系尚未确定。竖装吸入、读盘、连续退盘通过后再定槽口。")
    page.save(output/"disc.png")


def service():
    page = Page(5, "检修路径对照", "沿中央 X = 0 剖切    /    左为受阻试姿，右为分步试姿", 1870)
    fit = read(ROOT/"cad/layout/fit.json")
    access = read(ROOT/"cad/layout/access.json")
    page.line([(1200, 259), (1200, 1680)], FAINT, 1)
    page.line([(88, 905), (2312, 905)], FAINT, 1)
    for i, (name, title, note) in enumerate((
            ("BatteryDirect", "电池直接前抽", "预拆前屏、驱动板、存储和相关线缆后，仍碰主壳下沿。"),
            ("BatteryLift", "电池前移、抬高再抽出", "前移 34，抬高 18，继续前抽。与主壳的最小间隙约 2.91。"),
            ("Sub", "低音功放垂直上提", "即使假设已移除整片顶罩、检修板和相关线缆，仍碰握把。"),
            ("SubForward", "保留顶罩，从前面取出低音功放", "先取出右声道和电源。前移 70，下沉 35，再前移 200。"))):
        success, sub = i % 2 == 1, i >= 2
        color = TEAL if success else RUST
        x = 1266 if success else 90
        y = 984 if sub else 287
        page.cap(x, y, "ABCD"[i], title)
        page.text(x+1044, y, "分步试放" if success else "受阻", 26, color, 2, "rm")
        key = "Remove"+name
        info = fit["service_checks"][key]
        h = 558 if sub else 438
        region = (x, y+70, x+1044, y+h+70)
        focus = ((88, 210) if success else (108, 291)) if sub else (-25, 89)
        scene = Section(page, "centre", region, focus, 2.32 if sub else 3.23)
        scene.body(omit=info["release"])
        scene.layer(key, fill=color, opacity=.19, stroke=color, width=2)
        if not sub:
            start = (82, 74)
            pin = (3, 76)
            mark = (3, 125)
            tag = "主壳下沿"
        else:
            start = (166.5, 222)
            pin = (179, 304)
            mark = (229, 295)
            tag = "握把"
        points = [start]
        for dx, dy, dz in access["service"][name][2]:
            if dx:
                raise ValueError("Out-of-plane service arrow")
            points.append((points[-1][0]+dy, points[-1][1]+dz))
        path = [scene.xy(*p) for p in points]
        page.line(path, PAPER, 9)
        page.arrow(path, color, 5, length=18)
        for pt in path[:-1]:
            page.dot(pt, 7, color)
        a, b = scene.xy(*pin), scene.xy(*mark)
        page.line([a, b], INK, 1.75)
        page.dot(a, 6, color)
        page.text(b[0], b[1]-18, tag, 23, INK, 1, "mm", PAPER)
        page.text(x, y+h+117, note, 26, TEXT, 0)
    page.bottom("阴影为扫掠包络。D 距左右功放最近 1。各图预拆条件不同，详见 fit.json。手部操作和线缆随动待验证。")
    page.save(output/"service.png")


def covers():
    page = Page(6, "保留外形的三个检修开口", "三次独立试拆    /    只移动对应组件，其余零件保持原位", 1550)
    fit = read(ROOT/"cad/layout/fit.json")
    for x in (820, 1580):
        page.line([(x, 264), (x, 1396)], FAINT, 1)
    columns = (
        ("window", "屏幕内框", "向前抽出", (-105, -10, 259),
         "透明罩、内框和显示示意一起移出。", "平面屏留在原位，排线待断开。"),
        ("hatch", "进碟口检修盖", "向上提起", (0, 80, 267),
         "槽口饰框随 144 × 24 的小盖移出。", "光驱断线后可上提，握把留在原位。"),
        ("nozzle", "喷口组件", "沿轴向后下方", (80, 265, 115),
         "内外叶瓣、标牌和灯角随外罩移出。", "组件距脚底平面最近 37.27。"))
    for i, (key, title, direction, position, detail, next_step) in enumerate(columns):
        x = 440 + 760*i
        page.cap(x-342, 285, "ABC"[i], title)
        motion = render["renders"][key]["motion"]
        travel = np.linalg.norm(motion["delta_mm"])
        gap = fit["service_checks"][motion["action"]]["after_release"]["gap_mm"]
        page.text(x+339, 285, f'{len(motion["moving"])} 个对象', 25, TEXT, 1, "rm")
        xy = page.render(key, x, 764, 840)
        a, b = xy(position), xy(np.add(position, motion["delta_mm"]))
        page.line([a, b], PAPER, 10)
        page.arrow([a, b], TEAL, 5, length=18)
        page.dot(a, 7, TEAL)
        page.text(x-342, 1225, f"{direction} {travel:.0f}", 31, TEAL, 2)
        page.text(x+339, 1225, f"最小间隙 {gap:.1f}", 27, INK, 2, "rm")
        page.text(x-342, 1302, detail, 26, TEXT, 1)
        page.text(x-342, 1357, next_step, 26, TEXT, 1)
    page.bottom("箭头按原装配坐标投影。间隙按整段扫掠包络计算。连接、支撑、工具空间与公差未验证。")
    page.save(output/"covers.png")


def make_sheets():
    if not (render["model"] == slices["source"] == catalog["model"] == digest(ROOT/"cad/vintrox-layout.FCStd")
            == read(ROOT/"cad/layout/readback.json")["fcstd_sha256"]):
        raise ValueError("Use sections and triangles from the delivered layout")
    if digest(ROOT/"cad/layout/fit.json") != "d8038e7fa098dc0d355205d4a6959b521045d4ce572de7a75b520b8c8f96ed41":
        raise ValueError("Recheck drawing dimensions and leaders against the new fit report")
    for key, info in render["renders"].items():
        if info["png_sha256"] != digest(work/(key+".png")):
            raise ValueError("Stale render "+key)
    for first, second in (("opened", "closed"), ("looms", "core")):
        if render["renders"][first]["view"] != render["renders"][second]["view"]:
            raise ValueError("Unequal cameras in blended pair")
    output.mkdir()
    for draw in (overview, circuits, sections, disc, service, covers):
        draw()
    script_names = ("export_layout_views.py", "render_layout.py", "draw_layout.py",
                    "render_layout.sh", "drone_materials.py", "render_drone_concept.py")
    record = {**render, "sections_sha256": digest(work/"sections.json"),
              "section_positions": slices["planes"],
              "section_object_counts": {k: len(v) for k, v in slices["sections"].items()},
              "fit_sha256": digest(ROOT/"cad/layout/fit.json"),
              "scripts": {s: digest(ROOT/"tools"/s) for s in script_names},
              "sheets": {p.name: digest(p) for p in sorted(output.glob("*.png"))}}
    (output/"previews.json").write_text(json.dumps(record, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    output = work/"sheets"
    render = read(work/"render.json")
    slices = read(work/"sections.json")
    catalog = read(work/"views.json")
    parts = catalog["parts"]
    make_sheets()
