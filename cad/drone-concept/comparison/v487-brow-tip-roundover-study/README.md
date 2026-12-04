# v487 前罩下端圆角试作

前罩内衬在 v485 的跨方位取样中有 32 个超出参考外轮廓的命中点，集中在视频 07、08。以 v486 保存模型为基线，沿前罩两侧下端切出 R5 mm 轮廓，同时处理外罩、饰边和内衬。保存读回通过闭合实体与高级几何检查。外罩与饰边、内衬和两侧肩板保持原有接触，内衬与屏框的原有搭接约为 1,428 mm³。[跨方位取样](../v486-right-loop-width/baseline-cross-view-excess.json) · [几何与接触](candidate-check.json)

| 固定参考 | v486 | R5 试作 |
| --- | ---: | ---: |
| 视频十方位 | 86.82252% | 86.82033% |
| 静态七图 | 82.97495% | 82.97333% |
| 接触表十格 | 90.91713% | 90.91354% |

三组平均 IoU 均下降，采用 v486。复现时向 `tools/experiment_drone_brow_tip_roundover.py` 传入 v486 的保存 FCStd、网格 JSON、输出目录以及 `--radius 5 --assembly --cover-front`，再沿用 v486 固定相机进行对照。[视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)
