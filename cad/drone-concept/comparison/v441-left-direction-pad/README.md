# v441 屏幕左侧方向键

v440 的方向键底座与金色侧壳之间有 9.68 mm 空隙。视频第 90 帧从侧后方看，方向键超出参考机身边缘。v441 将底座移至侧壳表面，接触面积为 763.45 mm²。红色按钮与盘面接触，四个箭头各向盘面移动 0.20 mm。六个对象均保留，逐件检查其与其他对象的相交体积均小于 0.001 mm³。[参考、v440、v441 同尺度对照](direction-pad.jpg) · [几何测量](contacts.json)

用视频第 0、30、60、90 帧的红色按钮中心估计空间位置，再按已有侧壳表面确定底座深度。以固定相机投影红色按钮前端中心，四帧的均方根误差由 24.50 px 降至 8.49 px。静态图 01、02、05 独立检查的均方根误差由 37.18 px 降至 16.64 px。参考中的按钮弧面、侧壳曲率和边缘阴影仍有差异。[逐图按钮位置与拟合](button-center.json) · [v440 基线](../v440-screen-side-plaque/README.md)

| 固定参考组 | v440 平均轮廓 IoU | v441 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.71671% | 86.73307% |
| 静态七图 | 82.86072% | 82.87222% |
| 接触表十格 | 90.77090% | 90.81233% |

23 组部件观测中有 22 组达到投影屏宽 5% 的要求。第 60 帧左回环在 (651, 693) 的偏差为 17.03 px，占屏宽 9.56%。四根新增支柱、实测 210 × 160 × 2 mm 平面屏与 200 × 150 mm 可视区、外挂筒、两侧控件和格栅均保留。参考曲面屏及遮挡细节仍有不确定性。[部件](visible-components.json) · [回环](visible-loop-edges.json) · [视频对照](video-comparison/comparison-board.png) · [静态对照](stills-comparison/comparison-board.png) · [接触表对照](sheet-comparison/comparison-board.png)

FCStd 与 STEP 独立读回均为 874 个闭合实体。FreeCAD 四视角读回核对 667 个可见对象和 73 种颜色。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [读回检查](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [预览和转台](../../renders/render-manifest.json) · [复现流程](../../../../docs/drone-overlay-comparison.md)
