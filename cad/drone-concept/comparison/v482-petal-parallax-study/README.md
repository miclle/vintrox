# v482 喷口叶片邻帧视差与轴向试验

从参考视频五个方位的 31 个叶片取点估算深度。每个点使用前后各三帧，分别比较 7、9 和 13 px 的方形窗口。较稳定的三个取点位于视频 04 的 (448, 680)、(490, 680) 及视频 06 的 (601, 661)。它们与最近保存叶片表面的差向量沿喷口轴线约为 6.2–6.4 mm。估算基于轨道相机和局部亮度相关性，低对比度、遮挡和移动轮廓会影响深度。所有原始取点保留在报告中。[参考深度](reference-depth.json) · [CAD 距离](saved-shape-distances.json)

在 v455 的镜像叶片 1 和 3 上分别从局部 Z = 116 mm 和 105 mm 开始施加 1.38 倍轴向变换。保存后的叶片末端分别延伸约 1.9 mm 和 6.1 mm。两版各有 12 件对象改变，通过保存实体和接触检查。正式模型继续采用 v455。

| 保存模型 | 视频十方位 IoU | 静态七图 IoU | 接触表十格 IoU | 5% 内的观测组 |
| --- | ---: | ---: | ---: | ---: |
| v455 同配置复现 | 86.87550% | 83.03632% | 90.92498% | 13/17 |
| 116 mm 起点 | 86.86786% | 83.03479% | 90.92028% | 13/17 |
| 105 mm 起点 | 86.84870% | 83.03027% | 90.90842% | 13/17 |

两版最大取点偏差均为 9.93%。105 mm 方案使正后方视频 04 的叶片取点 RMS 从 9.83 px 降至 7.31 px，静态图 05 的最大偏差从 7.33% 升至 7.71%。[逐组报告](study-report.json) · [105 mm 视频对照](105/video/comparison-board.png)

深度估算使用 `tools/measure_drone_petal_parallax.py`，输入 v455 的固定视频相机、原参考视频及 `petal-ray-diagnostic/petal-points.json`。CAD 试作使用 `tools/experiment_drone_petal_axial.py`，传入 `--construction tip-splice --separate-solids --leaf-indices 1 3 --factor 1.38` 及对应的 `--station`。再用 `tools/finalize_drone_petal_axial.py` 恢复显示资源，沿用三组固定相机。候选保存了导出哈希，彩色 STEP 逐实体读回以正式交付包为准。
