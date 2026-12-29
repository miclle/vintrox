# 三个喷口的原尺寸对照

[04、05 原图与 06 线框来源](../../../references/alexander-shevchuk-drone/README.md) · [固定相机](../stills-comparison/cameras.json) · [原图局部标记](../landmarks/nozzles.json) · [整机评分方法](../../../docs/drone-overlay-comparison.md)

| 保存模型 | 后部大喷口 | 左右小喷口 | 像素与投影屏宽 |
| --- | --- | --- | --- |
| 改前，提交 `7d08cdd` | [大喷口](before/rear.png) | [两个小喷口](before/lower.png) | [测量](before/measurements.json) |

每张图按 04、05、06 排行。04 中靠近相机的是机身右侧小喷口，05、06 是左侧。每行依次为原图、保存模型的展示渲染、各占一半的叠加和边界诊断。原图在黑底上，CAD 按真实 alpha 合成到黑底。最后一列为方便辨认线条，将参考亮度降至 65%，原图和叠加不作此处理。黄色为手工标记，青色为 CAD 可见边界，红线连向最近的同组边界。06 的线框仅供几何交叉检查。

沿用七张静图中的原相机，只将画幅从 960 × 823 恢复至 1920 × 1646。网格读自保存的 FCStd。与整机流程相同，13 个支撑对象留在原件中，对照时排除，余下的 658 件一起投影。根据完整画面的不透明 ID 图先取边缘，然后在固定窗口里读数。对照两侧喷口时没有镜像、缩放或移动单张图。图中明暗还受材质、遮挡和布光影响。

每个窗口分别检查罩口分界和金属片末端。报告中的坐标以窗口左上角为原点，`box` 为原图中的左、上、右、下像素位置。按原点到同组可见边缘的最近距离计算 RMS、最大值和最大值除以实测平面屏八角投影横向跨度。反光、线框重叠和遮挡会带来标注误差，最近点也可能落在邻片或遮挡边。这些是用于改模的可见段单向诊断，不替换原 87 个视角的整机评分或原始部件测点，也不能据此确定隐藏形状与实物尺寸。

## 复现

在仓库根目录使用 [FreeCAD 与 Blender 环境](../../../docs/drone-overlay-comparison.md#从保存模型重建与复测)。以下命令读回改前文件并生成独立结果。当渲染工具或材质发生变化时，用记录所列提交的对应文件复现当时的效果。Metal 采样可能出现少量像素差异。

```sh
work=$(mktemp -d)
git show 7d08cdd:cad/vintrox.FCStd > "$work/before.FCStd"
tools/review_drone_nozzles.sh "$work/before.FCStd" "$work/before"
tools/review_drone_nozzles.sh cad/vintrox.FCStd "$work/current"
```

每次使用不存在的输出目录，结果在其 `boards/` 中。如果已有完整复测目录，可将其中的 `meshes.json` 作为第三个参数复用。工具核对源模型、相机、图片、网格与可见对象。无 Metal 时可设 `DRONE_DEVICE=CPU`。
