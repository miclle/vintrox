# Drone 参考逐图评审

当前评审入口为 v452。模型以参考目录中的六张编号图片、补充近景、十视角接触表和 `video-cam.mp4` 进行固定相机比较。此前取消的外挂筒、屏幕侧控件和格栅已按最新要求保留，四根支柱继续保留。

## 当前证据

- [v455 正式比较包](../cad/drone-concept/comparison/v455-lower-pod-rib-tangent/README.md)
- [视频十方位报告](../cad/drone-concept/comparison/v452-petal-tangential-0p90/video-comparison/comparison-report.json)
- [静态七图报告](../cad/drone-concept/comparison/v452-petal-tangential-0p90/stills-comparison/comparison-report.json)
- [接触表十格报告](../cad/drone-concept/comparison/v452-petal-tangential-0p90/sheet-comparison/comparison-report.json)
- [参考输入索引](../cad/drone-concept/comparison/review-index.json)
- [复现方法](drone-overlay-comparison.md)

当前平均 IoU 为视频 86.87399%、静态图 83.03301%、接触表 90.92213%。这些数值用于外观轮廓迭代，不代表完全一致、可打印、可装配或实物验收。v452 当前保存模型已重新复测 17 组主要部件观测，共 140 个参考取点，其中 13/17 组的最大取点偏差在投影屏幕宽度 5% 内，四组视频喷口叶片观测和静态图 05 的喷口叶片观测超出该阈值。详见正式包中的 `current-component-contours.json`。当前 v452 的三组整机评分仍未达到视频 90% 目标。

参考曲面屏由实测平面屏替代，平面尺寸为 `210 × 160 × 2 mm`。原作内部和遮挡细节无法从参考资料确认，继续按外观假设记录，不把不可观察内容写成已验证结构。
