# v508 前罩后段顶面

在视频第 5、20、30、45、50、190、205、220 和 290 帧，前罩后段平顶高出参考轮廓。以 v507 保存模型为基线，从世界坐标 Y = −25 mm 起向后渐降，到 Y = 7 mm 时降至 Z = 251.2 mm，降幅 2 mm。前口位置保留。21 条原有接合记录均保持接触。改动件通过闭合实体检查，四条已有的 OCCT 连续性检查结果一致。[固定视角近景](brow-study/reference-overlays.png) · [截面和接合](candidate-check.json)

| 固定参考 | v507 | v508 |
| --- | ---: | ---: |
| 视频十方位 | 86.88696% | 86.89937% |
| 静态七图 | 83.00680% | 83.00910% |
| 十格接触表 | 90.97338% | 90.99348% |
| 视频整圈 60 方位 | 86.80342% | 86.82083% |

前罩、翼板和大喷口的 140 个原取点均在投影屏宽 5% 内，最大为 4.83%。侧圆环口沿 56 点最大为 4.69%。第 60 帧左回环原评分仍为 7.94%，原点落在小喷口外罩边缘，其余 17 个原点最大为 4.80%。整圈 IoU 距 90% 还有 3.18 个百分点。[主要部件](current-component-contours.json) · [侧圆环口沿](side-lip/visible-lip.json) · [第 60 帧归属](../v507-red-wing-trailing-edge/left-loop-frame60/README.md) · [整圈](dense-video-audit/comparison-report.json)

四根支柱、外挂筒、屏幕侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区均保留。曲面屏效果、遮挡后的结构、制造和装配仍有验证限制。原生 FreeCAD 核对了 667 个可见对象，独立 STEP 读回 888 个闭合实体和 74 种漫反射颜色。[保存读回](readback-verification.json) · [原生显示](native-display/v508-isometric.png) · [STEP 颜色](step-colors.json)

用 FreeCAD 随附 Python 执行本包的 `rebuild.py`，将仓库 `tools` 与 FreeCAD 库加入 `PYTHONPATH`。传入 v507 的 `candidate.FCStd` 和新输出目录。独立重建的 1,041 份 BRep 与形状映射、原生显示 XML 和 667 条网格记录一致。用本包 `verify.py` 读回时依次传入基线 FCStd、候选 FCStd、候选 STEP 与报告路径。[重建核对](reproduction-check.json) · [渲染与逐点复测](../../../../docs/drone-overlay-comparison.md)
