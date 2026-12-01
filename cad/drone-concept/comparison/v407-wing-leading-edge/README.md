# v407 金色右翼前缘

沿 v402 的翼面安装深度与轮心位置，在原视频中量得的前缘站位位移上取半量，重建外缘、内漆面、折面、凸面和外漆面五件形体。最大局部站位位移为 3.85 mm，右翼六块轮心标记保留。五件几何的高级检查没有新增错误，九组接合的间隙均通过复测。[逐件几何与接合](profile-check.json) · [扫描输入](rebuild-wing/front-fit.json)

| 固定相机 | v402 | v407 |
| --- | ---: | ---: |
| 视频十方位 | 86.17782% | 86.21960% |
| 静态七图 | 82.66767% | 82.67596% |
| 拼图十格 | 90.03155% | 90.07413% |

第 180、210 帧右翼最大偏差分别为投影屏宽的 5.29%、7.65%，第 60 帧喷口为 8.42%。17 组历史采样有 11 组达到 5%。本版依据三组整机轮廓的改善采用前缘调整；四根支柱、实测平面屏、侧控件、格栅与外挂筒均保留。曲面罩及遮挡后的细节仍为外观近似。[视频对照](video-comparison/comparison-board.png) · [静态对照](stills-comparison/comparison-board.png) · [拼图](sheet-comparison/comparison-board.png) · [部件复测](visible-components.json)

保存的 FCStd 在 FreeCAD 原生四方位读回，697 个可见对象共 72 种颜色。STEP 从可见对象导出，独立读回为 872 个闭合实体。九张展示图和 12 秒转台使用保存模型网格。[读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json)

v407 的 FCStd 与 STEP 已从当前快照退役。历史版本保留三组基线对照与重建参数。重放原研究使用与网格清单 SHA-256 相同的 v407 输入。先用 `tools/export_saved_drone_meshes.py` 从该文件及同目录的 `concept-manifest.json` 生成网格，再用 FreeCAD 命令行运行以下脚本（通过 `-P tools` 加载项目模块）。传入 `--base` 指向本目录的 `candidate.FCStd`，`--mesh` 指向刚导出的网格，`--output` 指向新建的空目录，`--pose` 和 `--fit` 分别使用下方的姿态与前缘数据，比例为 `--scale 0.5`。从保存文件重建的五件翼板网格逐顶点、逐三角面与正式版完全一致，九组接合复测通过。[重建脚本](rebuild-wing/replay.py) · [安装姿态](rebuild-wing/half-angle.json) · [前缘数据](rebuild-wing/front-fit.json)
