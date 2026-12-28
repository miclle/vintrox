# 本轮改模前的基线

起点为提交 `4e9bba4b4a963f8a145e8e6688d718e727a4292c`。该提交保留原 FCStd、STEP、八方位展示图、所有叠加总图、原评分和两次位移试作。工作树只保留一套正式模型。可用以下命令单独取出基线，避免覆盖当前交付。

```sh
work=$(mktemp -d)
git show 4e9bba4:cad/vintrox.FCStd > "$work/base.FCStd"
tools/review_drone_model.sh "$work/base.FCStd" "$work/review"
```

FreeCAD 26.3.0 / OCCT 8.0.2、Blender 5.1.1 Cycles CPU 复测。1.1.4 网格归档与现环境的网格哈希不同，原 FCStd 哈希一致。重建的 10 视频、7 静态、10 拼图、60 整圈记录与起点报告的 `views` 数组全部相同。140 个原始前罩、翼板、喷口取点距离一致。导出网格只用于渲染，色彩和实体以保存模型为准。

- [整圈差异](orbit-diagnostics.json)的平均 IoU 为 91.24054%，最差第 160 帧为 87.40965%。60 帧中有 895,500 个 CAD 独有像素落在参考前景包围的暗区。这些区域既可能是深色零件和阴影，也可能是真实开口，原分全部保留。
- [局部复测](visible-details.json)的 436 个标注点组成 42 条轨迹，26 条在投影屏宽 5% 内。11 条闭合轮廓还检查反向最大偏差。[图中](detail-board.png)青色是 CAD 可见边界，红线和黄点是参考轨迹。第 90、240 帧的新轨迹单列为交叉检查，已有全周指标中包含这两个方位。
- 背壳转角的高光线与可见外缘不一定重合。第 60 帧回环标记落在小喷口遮挡区，原读数 7.94% 仍保留。标注有不确定性，不能把被遮挡的结构当成已知尺寸。
- [改模前十帧对照](comparison.png)与[各轮记录](../iterations/README.md)采用相同的固定帧序，图板与原始逐帧图哈希见[索引](board.json)。复现时先把本目录的 `orbit-diagnostics.json` 复制到空目录，再用 FreeCAD 环境的 Python 运行 `tools/archive_drone_iteration.py --baseline "$work/review" 空目录`。
