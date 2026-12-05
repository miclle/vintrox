# v508 前罩后段顶面

在视频第 5、20、30、45、50、190、205、220 和 290 帧，前罩后段平顶高出参考轮廓。以 v507 保存模型为基线，从世界坐标 Y = −25 mm 起向后渐降，到 Y = 7 mm 时降至 Z = 251.2 mm，降幅 2 mm。前口位置保留。21 条原有接合记录均保持接触。改动件通过闭合实体检查，四条已有的 OCCT 连续性检查结果一致。

| 固定参考 | v507 | v508 | 对比总图与报告 |
| --- | ---: | ---: | --- |
| 视频十方位 | 86.88696% | 86.89937% | [总图](video-comparison/comparison-board.png) · [报告](video-comparison/comparison-report.json) |
| 静态七图 | 83.00680% | 83.00910% | [总图](stills-comparison/comparison-board.png) · [报告](stills-comparison/comparison-report.json) |
| 十格接触表 | 90.97338% | 90.99348% | [总图](sheet-comparison/comparison-board.png) · [报告](sheet-comparison/comparison-report.json) |
| 视频整圈 60 方位 | 86.80342% | 86.82083% | [最差帧对照](dense-video-audit/orbit-160-comparison.png) · [报告](dense-video-audit/comparison-report.json) |

前罩、翼板和大喷口的 140 个原取点均在投影屏宽 5% 内，最大为 4.83%。侧圆环口沿 56 点最大为 4.69%。第 60 帧左回环原评分仍为 7.94%，原点落在小喷口外罩边缘，其余 17 个原点最大为 4.80%。整圈 IoU 距 90% 还有 3.18 个百分点。[主要部件](current-component-contours.json) · [侧圆环口沿](side-lip/visible-lip.json) · [底部回环](visible-loop-edges.json) · [整圈](dense-video-audit/comparison-report.json)

四根支柱、外挂筒、屏幕侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区均保留。曲面屏效果、遮挡后的结构、制造和装配仍有验证限制。原生 FreeCAD 核对了 667 个可见对象，独立 STEP 读回 888 个闭合实体和 74 种漫反射颜色。[保存读回](../readback-verification.json) · [原生显示](native-display/v508-isometric.png) · [STEP 颜色](step-colors.json)

当前目录仅保留固定相机、结构化评分报告、原生/STEP 证据及三组对比总图；v508 单轮过程文件（`brow-study/`、`rebuild.py`、`verify.py` 等）与逐视角叠加/边缘/差异散图已从工作树精简（可由 `cad/vintrox.FCStd` 重建或从提交 `6ebe78b` 追溯）。[渲染与逐点复测](../../docs/drone-overlay-comparison.md)
