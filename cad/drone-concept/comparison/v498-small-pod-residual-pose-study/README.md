# v498 小喷口口环姿态试作

从 v491 的保存实体重新测量小喷口叶片端面。测量脚本兼容端面附近有额外裁切顶点的叶片，并可从模型核对叶片数。四个视频方位的 16 个参考点到 v491 对应端面中点的最大距离为 10.19 px，出现在第 30 帧。口环拟合采用原有六个视频方位的口环标注，以一半拟合变换试作两侧镜像姿态。[v491 端面](v491-terminal-spacing.json) · [拟合结果](current-pose-fit.json) · [几何与接合](candidate-check.json)

| 固定参考 | v491 | v498 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.80859% |
| 静态七图 | 82.97915% | 82.97213% |
| 接触表十格 | 90.92383% | 90.90608% |

保存读回核对了 120 个小喷口零件。高级几何检查无新增错误，与支撑件无新增交叠。三组均值下降，正式版采用 v491。[试作端面](trial-terminal-spacing.json) · [视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)

用 `tools/experiment_drone_small_pod_pose.py` 从 v491 生成候选。平移和旋转参数见构建报告。恢复 v491 原生显示资源，再导出保存网格，用 v491 的三组固定相机重建对照。端面测量使用 `tools/measure_drone_pod_petal_spacing.py`。
