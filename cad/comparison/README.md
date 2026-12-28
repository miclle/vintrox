# VINTROX Drone 外观对照

这里保存当前外观的真实 CAD 渲染、固定相机、50% 透明叠加和轮廓差异，供原型调整时参考。十格接触表的分数不替代原视频整圈结果，轮廓评分不代表制造验收。

| 固定参考 | 平均 IoU | 对比总图与报告 |
| --- | ---: | --- |
| 视频十方位 | 91.28074% | [总图](video-comparison/comparison-board.png) · [报告](video-comparison/comparison-report.json) |
| 静态七图 | 87.45314% | [总图](stills-comparison/comparison-board.png) · [报告](stills-comparison/comparison-report.json) |
| 十格接触表 | 93.18573% | [总图](sheet-comparison/comparison-board.png) · [报告](sheet-comparison/comparison-report.json) |
| 视频整圈 60 方位 | 91.24054% | [最差帧对照](dense-video-audit/orbit-160-comparison.png) · [报告](dense-video-audit/comparison-report.json) |

87 个固定视角的加权均值为 91.16440%，视频整圈均值为 91.24054%，均超过 90% 门槛。前罩、翼板和大喷口的 140 个原取点均在投影屏宽 5% 内，最大为 4.83%。侧圆环口沿 56 点最大为 4.69%。第 60 帧左回环原评分仍为 7.94%，原点落在小喷口外罩边缘，其余 17 个原点最大为 4.80%。[87 视角审计](formal-87-audit.json) · [主要部件](current-component-contours.json) · [侧圆环口沿](side-lip/visible-lip.json) · [底部回环](visible-loop-edges.json) · [整圈](dense-video-audit/comparison-report.json)

本次正式报告使用固定的参考分割阈值 `max(RGB)>10`。阈值审计发现参考图黑背景的干净角落最高为 4，而 `RGB>18` 会把深色实体表面误归为背景。原 `RGB>18` 结果仍保存在[保守基线归档](conservative-th18-2026-12-28/)，对应视频十方位 86.90010%、整圈 86.82083%、87 视角加权 87.00290%。两套报告使用同一 FCStd、彩色 CAD 三角网格、相机和支柱排除规则，没有图像变形或逐件省略。

四根支柱、外挂筒、屏幕侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区均保留。曲面屏效果、遮挡后的结构、制造和装配仍有验证限制。原生 FreeCAD 核对了 667 个可见对象，独立 STEP 读回 888 个闭合实体和 74 种漫反射颜色。[保存读回](../readback-verification.json) · [原生显示](native-display/v508-isometric.png) · [STEP 颜色](step-colors.json)


[从保存模型复现](../../docs/drone-overlay-comparison.md) · [历史查阅入口](../../docs/storage-cleanup.md#查阅历史)

[参数化试作与保存读回](iterations/README.md) · [改模前基线](baseline/README.md)
