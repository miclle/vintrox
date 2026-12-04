# v507 红翼后缘

按 v506 的保存模型重建红翼金属包边与内侧漆面，将后缘中段沿世界坐标 Y 方向内收最多 0.75 mm，在上下两端渐收。后缘折面和两条白纹用同一轮廓裁切。第 30 帧红翼 24 个原取点的最大偏差为投影屏宽的 4.10%。4 mm 试作使该组偏差达到 9.79%，保留其对照和取舍记录。[截面、实体与接合](candidate-check.json) · [两种内收量及跨方位诊断](contour-study/README.md)

| 固定参考 | v506 | v507 |
| --- | ---: | ---: |
| 视频十方位 | 86.87595% | 86.88696% |
| 静态七图 | 83.00168% | 83.00680% |
| 十格接触表 | 90.96425% | 90.97338% |
| 视频整圈 60 方位 | 86.79212% | 86.80342% |

前罩、翼板和大喷口 140 个取点最大偏差为 4.83%，侧圆环口沿 56 个取点最大偏差为 4.69%。第 60 帧左回环的历史取点仍为 7.94%，原取点的遮挡和深度记录指向左小喷口外罩。整圈平均 IoU 距 90% 还有 3.20 个百分点。[主要部件](current-component-contours.json) · [侧圆环口沿](side-lip/visible-lip.json) · [回环](visible-loop-edges.json) · [第 60 帧归属复核](left-loop-frame60/README.md) · [整圈评分](dense-video-audit/comparison-report.json)

五件变更对象共有 25 条接合记录，最大间隙小于 0.000001 mm。FreeCAD 核对了 667 个可见对象，彩色 STEP 读回 888 个闭合实体和 74 种漫反射颜色。独立重建核对了 1,040 份 BRep 与形状映射、FreeCAD 原生显示 XML 和 667 条网格记录。[保存读回](readback-verification.json) · [STEP 颜色](step-colors.json) · [FreeCAD 原生显示](native-display/v507-isometric.png) · [独立重建](reproduction-check.json)

保留四根支柱、外挂筒、屏幕侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区。曲面屏效果、遮挡后的结构与实际制造和装配仍有验证限制。四根支柱在展示和原生模型中可见，轮廓评分沿用既定的支柱排除范围。[视频对照](video-comparison/comparison-board.png) · [静态对照](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

用 FreeCAD 随附 Python 执行本包的 `rebuild.py`，将仓库 `tools` 与 FreeCAD 库加入 `PYTHONPATH`。传入 v506 的 `candidate.FCStd` 和新的输出目录，默认内收 0.75 mm。用本包的 `verify.py` 核对保存几何及独立 STEP，依次传入基线 FCStd、候选 FCStd、候选 STEP 和报告路径。[完整渲染与测量流程](../../../../docs/drone-overlay-comparison.md)

v508 发布后保留本版 FCStd、相机、原始参考帧、对照总图、评分、回环归属及重建记录。旧 STEP 和重复逐视角图可从 v507 发布提交 `5752409` 取回。
