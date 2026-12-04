# v493 前罩横向扩宽试作

第 270 帧的前罩侧缘有一条连续缺口。以 v491 保存模型为输入，将前罩与内衬沿 X 扩至 102%，比较三组固定相机。第 270 帧整机 IoU 由 90.05945% 升至 90.23084%。[外缘近景](../v491-right-loop-refinement/boundary-crops.png) · [保存读回](candidate-check.json)

| 固定参考 | v491 | 102% 试作 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.83991% |
| 静态七图 | 82.97915% | 82.92409% |
| 接触表十格 | 90.92383% | 90.95518% |

17 组既定部件取点均达到 5% 容差，最大偏差 4.83%。静态七图均值下降 0.05506 个百分点，正式模型采用 v491。[部件取点](current-component-contours.json) · [视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)

用 `tools/experiment_drone_front_brow_contract.py --scale 1.02 --revision v493-brow-width` 重建候选。保存模型及显示资源均取自 v491，网格按现行方法从 v491 重建。正式比较沿用 v491 相机。
