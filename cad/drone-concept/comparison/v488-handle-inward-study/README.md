# v488 提手支臂内收试作

依据跨方位取样中的提手支臂差异，在 v486 保存模型上保持握把位置，将两侧支臂绕各自根部向内转 1°。共调整 12 个对象，包含支臂、嵌面、端箍与标记。几何与接触检查均通过。[跨方位取样](../v486-right-loop-width/baseline-cross-view-excess.json) · [几何和接触](candidate-check.json)

| 固定参考 | v486 | 内收 1° |
| --- | ---: | ---: |
| 视频十方位 | 86.82252% | 86.79308% |
| 静态七图 | 82.97495% | 82.96838% |
| 接触表十格 | 90.91713% | 90.90199% |

三个平均分均下降，正式模型沿用 v486。复现时以 v486 保存 FCStd 和导出的网格运行 `tools/experiment_drone_handle_tilt.py --angle 1`，再用 `tools/finalize_drone_petal_axial.py` 恢复原生显示资源并重建变更件网格。[视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)
