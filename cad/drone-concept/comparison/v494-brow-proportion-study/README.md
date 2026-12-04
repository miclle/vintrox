# v494 前罩宽度与深度试作

以前罩后沿为深度基准，将 v491 前罩总成的宽度扩至 101%、深度缩至 98%。前罩、内衬、饰边、肩板和表面细节共 21 个对象参与变换。保存读回确认实测平面屏和四根支柱的几何保留。[构建与读回](candidate-check.json)

| 固定参考 | v491 | v494 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.85005% |
| 静态七图 | 82.97915% | 82.95801% |
| 接触表十格 | 90.92383% | 90.94014% |

第 270 帧 IoU 达到 90.12626%。17 组已标注部件取点均在 5% 内，最大偏差 4.83%。静态七图平均 IoU 仍低于 v491，正式交付采用 v491。[部件取点](current-component-contours.json) · [视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)

用 `tools/experiment_drone_front_brow_contract.py --scale 1.01 --depth-scale 0.98 --revision v494-brow-proportions` 重建。在 `--base` 和 `--appearance-source` 传入 v491 的保存模型，`--base-mesh` 传入由该模型导出的网格，再用 v491 三组固定相机复算。
