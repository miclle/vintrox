# v509 小喷口外罩中段试作

第 175–250 帧中，外罩在多个方位有一侧多出、另一侧缺失的轮廓。试作沿小喷口各自的局部 Y 轴移动内外壁的中间截面，保留根部、口部截面及口环和叶片的保存几何。两种偏移量均通过外罩闭合实体检查。3 mm 试作的 96 条原有接合均保持接触，彩色 STEP 核对了 888 个闭合实体和 74 种颜色。[基线近景](baseline-pod-edges.png) · [3 mm 实体与接合](offset-3/candidate-check.json) · [STEP 读回](offset-3/readback-verification.json)

| 固定参考 | v508 | 3 mm 试作 |
| --- | ---: | ---: |
| 视频十方位 | 86.89937% | 86.91664% |
| 静态七图 | 83.00910% | 83.02249% |
| 十格接触表 | 90.99348% | 91.00576% |
| 视频整圈 60 方位 | 86.82083% | 86.83158% |

3 mm 和 1 mm 两种试作使第 60 帧左回环原标注的最大偏差分别升至 10.80% 和 8.98%。偏差增量集中在喷口与回环交界，其余 17 个原点的最大偏差仍是 4.80%。继续采用 v508。3 mm 版的 140 个主要部件原取点均满足 5% 容差。[3 mm 回环读数](offset-3/visible-loop-edges.json) · [1 mm 回环读数](offset-1/frame60-check.json) · [3 mm 整圈评分](offset-3/dense/comparison-report.json)

用 FreeCAD 随附 Python 运行本目录的 `rebuild.py`，将仓库 `tools` 和 FreeCAD 库加入 `PYTHONPATH`，传入 v508 的 `candidate.FCStd`、新输出目录及 `--offset 1` 或 `--offset 3`。从试作的保存文件导出网格，再使用随本包保存的固定相机复现。其余正式相机和比较命令见 v508。[v508 交付](../v508-brow-rear-deck/README.md)
