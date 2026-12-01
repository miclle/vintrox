# v433 屏幕下部控制条端座

第 30 帧中，带螺钉的端块后方露出一段短支承面。取第 22 至 38 帧的七个方位测量下缘，初版支承面的下缘平均偏离亮度边缘 3.39 px。将支承面下缘提高 1.5 mm，后端收短 1.5 mm，并在与底盘接触处按原底盘实体避空。两侧支承面并入原下部控制条外壳。端块后的遮挡深度为外观假设。[十四帧同尺度对照](control-rail-sequence.jpg) · [参数、原图采样与实体交叠](control-rail-measurements.json)

最终版在第 30 帧覆盖原先缺少的 719 个参考前景像素，另有 28 个新增像素落在参考前景以外。第 210 帧的对侧结构位于暗部，730 个新增像素均落在参考掩膜外。采用对称支承面依据相邻帧可见的下缘。比较沿用原相机、相同前景阈值和四支柱排除规则。

| 固定参考 | v432 平均 IoU | v433 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.71685% | 86.71768% |
| 静态七图 | 82.83793% | 82.83975% |
| 接触表十格 | 90.78724% | 90.79109% |

第 60 帧左回环与第 180 帧右回环的最大偏差分别为投影屏宽的 9.59% 和 6.92%。其余 21 组采样在 5% 以内。实测屏幕使用 210 × 160 × 2 mm 平面屏，保留 200 × 150 mm 可视区、四支柱、单侧外挂筒、屏幕侧控件和格栅。参考曲面屏、暗部与遮挡细节仍限制外观复原。[部件采样](visible-components.json) · [回环采样](visible-loop-edges.json) · [视频叠加](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

保存模型与 STEP 独立读回得到 872 个闭合实体。FreeCAD 原生四视图验证 697 个可见对象、72 种颜色。四根支柱及其支座参与读回检查。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [复现方法](../../../../docs/drone-overlay-comparison.md)
