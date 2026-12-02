# v440 屏幕右侧铭牌

参考图 03 的右侧格栅下写有 GENERAL、UTILITY、SYSTEM，三个首字母落在红条上。图 02 和 05 从不同角度露出左侧同一块金色面板。v440 去掉左侧重复的铭牌，将右侧铭牌贴合金色侧壳，并将三行字做成 FCStd 与 STEP 中可见的实体。[三张原图、v439 与 v440 的同尺度对照](screen-side-plaques.jpg) · [v439 基线](../v439-rear-warning-lettering/README.md)

右铭牌与侧壳的最近距离从 9.98 mm 降至零。底片背面与侧壳接触面积为 1061.41 mm²。铭牌靠近最下方格栅横肋，尺寸受现有侧壳平面限制。字形、厚度和底片圆角按参考图近似。四根新增支柱、单侧外挂筒、两侧控件和格栅保留。实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。参考屏曲率及遮挡细节仍有不确定性。

| 固定相机参考组 | v439 平均轮廓 IoU | v440 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.68299% | 86.71671% |
| 静态七图 | 82.84975% | 82.86072% |
| 接触表十格 | 90.74130% | 90.77090% |

固定相机比较仅按既定规则排除四根新增支柱区域。23 组部件观测中有 22 组达到投影屏宽 5% 的要求。第 60 帧左回环的标注在 (651, 693)，距最近可见回环边缘 17.03 px，占屏宽 9.56%。[主要部件](visible-components.json) · [回环误差](visible-loop-edges.json) · [视频叠加](video-comparison/comparison-board.png) · [静态图叠加](stills-comparison/comparison-board.png) · [接触表叠加](sheet-comparison/comparison-board.png)

FCStd 与 STEP 独立读回均有 874 个闭合实体。FreeCAD 原生四视角核对了 667 个可见对象和 73 种颜色。九张预览与 12 秒转台绑定同一保存模型。[读回报告](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [复现流程](../../../../docs/drone-overlay-comparison.md)
