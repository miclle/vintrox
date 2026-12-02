# v439 后喷口警示标牌

正后方和两个侧后方能看到上方粗体 `WARNING` 和下方的小字。静态原图 04 中可辨的副标前段为「マテリアル」，后段字样仍待确认。v439 将标题和可辨副标做成沿原有标牌曲面贴合的实体，在 FreeCAD 和 STEP 中均可见。0.10 mm 为显示字形所用的建模厚度。感叹号继续由渲染器绘制。[同尺度对照，左为参考，中为 v438，右为 v439](warning-lettering.png) · [参考原图 04](../../../../references/alexander-shevchuk-drone/alexander-shevchuk-04.jpg)

| 固定参考组 | v438 平均轮廓 IoU | v439 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.68313% | 86.68299% |
| 静态七图 | 82.84966% | 82.84975% |
| 接触表十格 | 90.74130% | 90.74130% |

两行字共增加 16 个闭合实体。保存的 FCStd 与 STEP 独立读回均为 856 个闭合实体，逐实体体积和相对差为 0.000062%。FreeCAD 原生四视角核验覆盖 667 个可见对象和 73 种颜色，原有 665 个可见对象的颜色逐项一致。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [独立读回](readback-verification.json) · [颜色与显示](native-display/native-display-verification.json) · [新增实体与逐图比较](warning-lettering.json)

四根支柱、外挂筒、屏幕侧控件和格栅均保留。实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。23 组主要部件观测中 22 组达到投影屏宽的 5%。第 60 帧左回环仍有一个点偏差 9.56%。此版本的改动集中在标牌表面。参考屏曲率、遮挡部位以及主壳的高级曲面边线检查仍有限制。[主要部件](visible-components.json) · [回环](visible-loop-edges.json) · [遮挡复核](loop-occlusion-neighborhoods.json) · [v438 基线与主壳检查](../v438-small-pod-petal-hems/README.md)

固定相机和保存网格的复现方法见[比较流程](../../../../docs/drone-overlay-comparison.md)。[视频对照](video-comparison/comparison-board.png) · [静态图对照](stills-comparison/comparison-board.png) · [接触表对照](sheet-comparison/comparison-board.png)
