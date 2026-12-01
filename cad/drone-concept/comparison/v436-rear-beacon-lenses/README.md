# v436 后部指示灯端透镜

原视频的两枚红色端透镜在侧后方呈浅弧。取第 60、120、180 帧中透镜与暗环交界处的红色通道梯度拟合截面，再在第 90、150 帧复测。两枚透镜改用浅球冠，半径约 6.33 mm，高约 2.79 mm。灯体与环箍围绕固定的底座端一起调整，左右镜像。深度为外观推定。

保存模型的对象 ID 渲染显示，左右各五个视角的平均边缘距离全部下降。十组均值由 2.67 降至 0.85 px。两个未参与拟合的方位中，四组均值为 0.71–0.90 px。透镜与灯体的接触间隙及交叠体积均为零。原有灯体与后结构框的交叠从每侧 27.84 增至 41.20 mm³，仍属外观模型的装配限制。[局部同尺度对照](beacon-lenses.jpg) · [观测、拟合与接合检查](beacon-measurements.json)

| 固定参考 | v435 平均轮廓 IoU | v436 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.62833% | 86.63893% |
| 静态七图 | 82.78428% | 82.77995% |
| 接触表十格 | 90.72113% | 90.72868% |

原有 23 组部件观测中 21 组达标。第 60 帧左回环偏差为 9.56%，第 180 帧右回环为 5.82%。四根支柱、单侧外挂筒、屏幕侧控件和格栅保留，平面屏使用 210 × 160 × 2 mm 本体和 200 × 150 mm 可视区。参考曲面和遮挡处仍有限制。[部件](visible-components.json) · [回环](visible-loop-edges.json) · [视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

FCStd 与 STEP 独立读回得到 872 个闭合实体。FreeCAD 原生四视图核对了 697 个可见对象及 72 种颜色。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [实体读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json)
