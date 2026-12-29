"""Make the connector service sheet from unwarped views of the saved CAD."""

import argparse
from pathlib import Path
import json

from PIL import Image, ImageDraw

from draw_layout import FAINT, INK, PAPER, RUST, TEAL, TEXT, Page, mul
from verify_layout import CAD, digest, read, require


class ServiceSheet(Page):
    def __init__(self, folder):
        self.h = 2130
        self.image = Image.new("RGB", mul((2400, self.h)), PAPER)
        self.d = ImageDraw.Draw(self.image)
        self.folder = folder
        self.rect(88, 57, 103, 87, RUST)
        self.text(119, 72, "VINTROX    /    ONE", 28, INK, 2)
        self.text(2313, 72, "内部布局研究       /       检修补充", 26, TEXT, 1, "rm")
        self.line([(88, 110), (2312, 110)], FAINT, 1.5)
        self.text(84, 180, "前抽检修时，短线保持连接", 60, INK, 2)
        self.text(2312, 187, "34 步试拆中的两次前移    /    按原生实体分组", 28, TEXT, 0, "rm")

    def shot(self, key, x, y, h):
        with Image.open(self.folder/(key+".png")) as source:
            crop = source.crop(source.getchannel("A").getbbox())
            w = crop.width*h/crop.height
            scaled = crop.resize(mul((w, h)), Image.Resampling.LANCZOS)
            self.image.paste(scaled, mul((x-w/2, y-h/2)), scaled.getchannel("A"))
        return lambda u, v: (x+(u-.5)*w, y+(v-.5)*h)

    def draw(self, dest):
        self.cap(90, 284, "A", "屏幕与驱动板一同前移")
        self.text(892, 285, "从背面看面板和两只插头", 28, TEXT, 1)
        self.shadow(402, 923, 420, 72)
        self.shot("screen", 410, 632, 612)
        a = self.shot("ribbon", 1188, 634, 482)
        self.note(a(.54, .25), (961, 405), "显示驱动板", "背面视角")
        self.note(a(.246, .277), (956, 629), "两个插头", "沿 +X 各拔 12", color=RUST)
        self.note(a(.84, .30), (1470, 474), "屏幕排线", "保持原弯曲", side="right")
        self.note(a(.965, .75), (1470, 787), "左侧排线板", "宽 10，厚 2.4", side="right")
        self.line([(1670, 321), (1670, 905)], FAINT, 1.5)
        self.text(1745, 356, "先前移 30，再前移 85", 35, TEAL, 2)
        for i, text in enumerate(("移走内框后，面板、排线和驱动板",
                                  "带着两个插头前移。拔开视频和供电",
                                  "插头，再将屏幕组件向前取出。")):
            self.text(1745, 447+48*i, text, 28, INK)
        self.text(1745, 658, "若只抽面板", 30, RUST, 2)
        for i, text in enumerate(("驱动板留在原位，试设排线即使拉直，",
                                  "面板也只能前移约 3.46。需实测排线",
                                  "长度、连接器位置和可用弯曲半径。")):
            self.text(1745, 732+48*i, text, 27, TEXT)
        self.line([(88, 983), (2312, 983)], FAINT, 1.5)
        self.cap(90, 1047, "B", "主板、存储和集线器同时前移 150")
        self.text(895, 1049, "主板组合正面", 28, TEXT, 1)
        self.text(1758, 1049, "主板组合背面", 28, TEXT, 1)
        self.shadow(409, 1732, 470, 88)
        self.shot("withdraw", 415, 1414, 676)
        b = self.shot("module", 1145, 1425, 458)
        c = self.shot("reverse", 1954, 1425, 458)
        self.note(b(.43, .072), (1008, 1133), "Pi 4B")
        self.note(b(.35, .68), (887, 1606), "SSK", "带壳本体")
        self.note(b(.915, .36), (1425, 1215), "有源集线器", "试放包络")
        self.note(c(.066, .215), (1669, 1395), "上行线", "保留两端")
        self.note(c(.153, .68), (1669, 1604), "存储线", "保留两端")
        self.line([(88, 1800), (2312, 1800)], FAINT, 1.5)
        for x, title, detail in ((90, "20 个对象一起移动", "包含四个插头和两条短线，未设计托架。"),
                                 (875, "离主壳最近 0.72", "最窄处在集线器，未计安装公差。"),
                                 (1646, "离暂放插头最近 3", "USB 3 与 mini-HDMI 插头最近。")):
            self.text(x, 1871, title, 34, TEAL, 2)
            self.text(x, 1942, detail, 27, TEXT)
        self.bottom("预拆件与需弯动的线体按阶段移出。只校核刚体路径和线长必要条件，手指、锁扣和线束随动待测。")
        self.save(dest)


def draw(folder, output):
    data = read(folder/"render.json")
    require(data["plugs_sha256"] == digest(CAD/"layout/plugs.json")
            and data["model"] == digest(CAD/"vintrox-layout.FCStd"), "Stale service study")
    for name, row in data["renders"].items():
        require(row["png_sha256"] == digest(folder/(name+".png")), "Stale service render")
    output.mkdir()
    ServiceSheet(folder).draw(output/"connected.png")
    data["sheet_sha256"] = digest(output/"connected.png")
    sources = ("render_layout_service.py", "draw_layout_service.py", "export_layout_views.py",
               "render_layout.py", "draw_layout.py", "drone_materials.py", "render_drone_concept.py")
    data["scripts"] = {key: digest(Path(__file__).parent/key) for key in sources}
    (output/"connected.json").write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    draw(opts.folder, opts.output)
