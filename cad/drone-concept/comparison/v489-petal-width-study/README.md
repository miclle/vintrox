# v489 喷口叶片切向宽度试作

从 v486 保存模型出发，对第 0、1、3、4 号镜像叶片组施加 0.98 倍切向比例，共涉及 36 个对象。沿用三组固定相机和原有 140 个取点。[构建记录](candidate-check.json)

| 固定参考 | v486 | 试作 |
| --- | ---: | ---: |
| 视频十方位 | 86.82252% | 86.83140% |
| 静态七图 | 82.97495% | 82.98051% |
| 接触表十格 | 90.91713% | 90.92486% |

5% 以内的取点组由 17 组降至 13 组，最大偏差由投影屏宽的 4.83% 升至 5.97%。正式版选用 v486，候选的逐点与整机评分可独立核对。[逐点报告](current-component-contours.json) · [视频](video/comparison-board.png) · [静态图](stills/comparison-board.png) · [接触表](sheet/comparison-board.png)

复现时从 v486 保存模型和网格运行 `tools/experiment_drone_petal_contract.py --factor 0.98 --indices 0 1 3 4`。将报告中的 `base_fcstd_sha256` 同时写入 `baseline_fcstd_sha256` 供 `tools/finalize_drone_petal_axial.py` 使用。采用恢复显示资源后的模型渲染。
