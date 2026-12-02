# v442 顶壳两侧的金色肩部

参考视频里，翼板与提手之间露出金色圆弧。在前侧斜视图中，v441 的灯座上缘低于这段圆弧。沿用既有视频相机，从左右两侧共 12 帧取 130 个可见上缘像点。用其中七帧拟合镜像椭球的上半面，另外五帧检查投影。采用横向半径 8 mm 时，两组平均竖向误差分别为 0.46 和 0.56 px。不同截面也能拟合该弧线，遮挡处的厚度仍是外观假设。[采样与截面比较](shoulder-fit.json)

两侧肩部与顶壳合为一个实体，下缘延伸至壳面并按相邻侧板、灯座和灯体裁切。视频第 0 帧与第 240 帧的 12 条固定扫描线上，原图与保存模型的平均上缘距离由 15.92 px 降至 0.75 px。局部仍有亮度和接缝差异。[原图、v441、v442 同尺度对照](shoulder-comparison.jpg) · [v441 灯座试作](../v441-left-direction-pad/README.md)

| 固定参考组 | v441 平均轮廓 IoU | v442 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.73307% | 86.78393% |
| 静态七图 | 82.87222% | 82.94786% |
| 接触表十格 | 90.81233% | 90.85922% |

23 组主要部件观测中 22 组达到投影屏宽 5% 的要求。第 60 帧左回环在 (651, 693) 处偏差为 17.03 px，占投影屏宽 9.56%。实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。四根新增支柱、单侧外挂筒、侧控件和格栅均保留。比较沿用固定相机及原有支柱排除规则。[主要部件](visible-components.json) · [回环](visible-loop-edges.json) · [视频叠加](video-comparison/comparison-board.png) · [静态图叠加](stills-comparison/comparison-board.png) · [接触表叠加](sheet-comparison/comparison-board.png)

含肩部的顶壳经 STEP 往返后保存；往返前后各取 341 个裁切面内采样点，双向最大表面距离均小于 0.000001 mm。FCStd 与 STEP 独立读回均为 874 个闭合实体，逐实体体积和的相对差为 0.0000415%。FreeCAD 四视角读回核对 667 个可见对象和 73 种颜色。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [独立读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [预览与转台](../../renders/render-manifest.json) · [比较流程](../../../../docs/drone-overlay-comparison.md)
