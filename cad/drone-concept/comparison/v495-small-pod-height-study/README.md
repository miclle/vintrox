# v495 两侧小喷口高度试作

第 60 和 210 帧的小喷口端部同时有多出和缺失区域。以 v491 为基线，将两套小喷口总成各向下平移 2 mm，口环、叶片和小喷口外罩一起移动。保存读回确认两侧外罩与腹板分别搭接约 483 mm³，与支柱组件无新增交叠。[端部近景](../v491-right-loop-refinement/boundary-crops.png) · [构建与搭接记录](candidate-check.json)

| 固定参考 | v491 | v495 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.78118% |
| 静态七图 | 82.97915% | 82.92302% |
| 接触表十格 | 90.92383% | 90.90471% |

三组平均 IoU 均下降，正式交付采用 v491。复现使用 `tools/experiment_drone_small_pod_pose.py --offset 0 0 -2 --rotation-vector 0 0 0`，恢复 v491 的原生显示资源后，从候选保存模型导出网格并按原相机重建对照。[视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)
