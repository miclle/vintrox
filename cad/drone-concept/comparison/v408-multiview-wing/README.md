# v408 金色右翼多视角修订

以 v407 为基线，在视频和静态图的固定相机下，从可见右翼外缘取得 1027 个图像对应点，并沿用第 180、210 帧的原有人工采样。重建翼板的外缘、内漆面、折面、凸面和外漆面，再绕安装座中心对右翼八个对象作同一刚性旋转。原图上的暗部和遮挡会影响外缘对应，拟合所用图像复测属于样本内比较。[站位参数](stations.json) · [安装姿态](mount.json) · [形体与接合检查](profile-check.json)

| 固定参考组 | v407 平均 IoU | v408 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.21960% | 86.29969% |
| 静态七图 | 82.67596% | 82.70208% |
| 接触表十格 | 90.07413% | 90.13135% |

第 180、210 帧右翼最大采样偏差分别从投影屏宽的 5.29%、7.65% 降至 4.50%、6.43%。17 组部件采样中 12 组达到 5% 目标，其余为该右翼方位及四组喷口叶片。四根支柱、外挂筒、侧控件、格栅和实测平面屏均保留。IoU 沿用原评分及四支柱排除规则。[部件复测](visible-components.json) · [右翼近景](visible-wing-edges.png) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [拼图](sheet-comparison/comparison-board.png)

从 FreeCAD 模型 保存读回，原生四方位显示 697 个可见对象和 72 种颜色。独立读回 STEP 得到 872 个有效闭合实体。实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm，曲面屏效果与不可观察结构仍为外观近似。[读回记录](readback-verification.json) · [原生四方位](native-display/native-display-verification.json)

v408 的逐组评分、相机、对照总图、部件测量和原生显示记录保留为基线。当前正式模型及逐图证据见 [v409 交付包](../v409-paired-petal-hinges/README.md)。
