# VINTROX Drone v508 外观基线

v508 是独立外观迭代的收口版本。保留真实 CAD 渲染、固定相机、50% 透明叠加和轮廓差异作为后续原型的外观对照。十格接触表的分数不替代原视频整圈结果。

| 固定参考 | v508 平均 IoU | 对比总图与报告 |
| --- | ---: | --- |
| 视频十方位 | 86.89937% | [总图](video-comparison/comparison-board.png) · [报告](video-comparison/comparison-report.json) |
| 静态七图 | 83.00910% | [总图](stills-comparison/comparison-board.png) · [报告](stills-comparison/comparison-report.json) |
| 十格接触表 | 90.99348% | [总图](sheet-comparison/comparison-board.png) · [报告](sheet-comparison/comparison-report.json) |
| 视频整圈 60 方位 | 86.82083% | [最差帧对照](dense-video-audit/orbit-160-comparison.png) · [报告](dense-video-audit/comparison-report.json) |

前罩、翼板和大喷口的 140 个原取点均在投影屏宽 5% 内，最大为 4.83%。侧圆环口沿 56 点最大为 4.69%。第 60 帧左回环原评分仍为 7.94%，原点落在小喷口外罩边缘，其余 17 个原点最大为 4.80%。整圈 IoU 距 90% 还有 3.18 个百分点，第 160 帧最低，为 82.22%。[主要部件](current-component-contours.json) · [侧圆环口沿](side-lip/visible-lip.json) · [底部回环](visible-loop-edges.json) · [整圈](dense-video-audit/comparison-report.json)

四根支柱、外挂筒、屏幕侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区均保留。曲面屏效果、遮挡后的结构、制造和装配仍有验证限制。原生 FreeCAD 核对了 667 个可见对象，独立 STEP 读回 888 个闭合实体和 74 种漫反射颜色。[保存读回](../readback-verification.json) · [原生显示](native-display/v508-isometric.png) · [STEP 颜色](step-colors.json)


[从保存模型复现](../../docs/drone-overlay-comparison.md) · [历史查阅入口](../../docs/storage-cleanup.md#查阅历史)
