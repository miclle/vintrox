# v492 两侧小喷口叶片宽度试作

在 v491 保存模型中，将两侧 28 片小喷口叶片沿各自局部切向缩至 96%。固定相机覆盖视频十方位、静态七图及接触表十格。[构建与保存读回](candidate-check.json)

| 固定参考 | v491 | 96% 试作 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.82971% |
| 静态七图 | 82.97915% | 82.98124% |
| 接触表十格 | 90.92383% | 90.92388% |

全部 28 片通过闭合实体检查。独立复测发现 28 处端面边界改变，最大 0.81 mm。240 对接合中 60 对的间隙扩大，最大间隙为 1.60 mm。正式模型采用 v491。[端面与间隙](contact-verification.json) · [视频对照](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)

从 v491 的保存 FCStd 运行 `tools/experiment_drone_lower_pod_rib_tangent.py --scale 0.96`，用 `tools/restore_candidate_display.py` 恢复显示资源。重新导出保存模型网格，用 v491 的相机生成三组对照。独立复测使用 `tools/verify_drone_lower_pod_lip.py`。
