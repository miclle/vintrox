# v504 侧圆环口沿轴向试作

第 240 帧历史标注 (628, 375) 距完整口沿的投影凸轮廓 16.14 px，并落在该口沿的可见边缘上。邻帧估深点距口沿、内锥和悬边表面分别为 0.78、0.79、0.87 mm。完整圆环投影和可见边缘测量都保留。原始 56 个标注继续用于复测。[完整轮廓](baseline/side-ring-baseline.json) · [可见边缘](baseline/visible-lip.json) · [第 230–250 帧近景](lip-frames.png)

第 30 帧左口沿的中段在像点 (539, 477) 处距保存口沿表面 6.60 mm。以 v502 的圆环中心轴为基准，将两侧口沿朝机身内侧延伸 1.5 mm，保留外侧轴向位置和最大半径。采用同一组邻帧三维点测量，左侧中段八点的平均表面距离从 3.20 降至 2.03 mm，右侧第 240 帧六点从 0.65 增至 1.28 mm。第 30 帧原始标注到可见口沿的最大距离从投影屏宽的 8.05% 增至 8.89%。两件闭合实体通过保存读回，压边、悬边、法兰和筒体仍接合，口沿与内锥之间出现 0.0034 mm 间隙。正式模型采用 v502。[第 30 帧近景](lip-frame30.png) · [表面测量](surface-summary.json) · [试作可见边缘](trial/visible-lip.json) · [保存实体](trial/candidate-check.json)

| 固定参考 | v502 | 内伸 1.5 mm |
| --- | ---: | ---: |
| 视频十方位 | 86.87527% | 86.87534% |
| 静态七图 | 83.00168% | 83.00168% |
| 接触表十格 | 90.96241% | 90.96251% |

从 v502 的保存模型运行本包的 `rebuild.py`，传入 FCStd 和新输出目录。将仓库 `tools` 与 FreeCAD 库加入 `PYTHONPATH`。使用 `measure_drone_petal_parallax.py` 和本目录 `cameras.json`、`lip-30-points.json`、`lip-points.json` 重算原视频邻帧深度。使用 `measure-lip-depth.py` 计算保存各零件的表面距离。使用同组相机渲染对象 ID 后，运行 `measure-visible-lip.py` 并传入相机、对象 ID 目录、保存模型网格、`side-ring-fit.json` 和输出路径。[视频](trial/video/comparison-board.png) · [静态图](trial/stills/comparison-board.png) · [接触表](trial/sheet/comparison-board.png) · [渲染流程](../../../../docs/drone-overlay-comparison.md)
