# v413 底部回环可见外缘

v412 的历史回环标注含相邻壳面和近黑背景像素。保留原有六组观测，另在五个视频方位沿回环下方可辨的外缘选取纵向剖面。在每处引导点上下 19 px 内，对相邻三个像素列的亮度进行检查，记录阈值 3、6、12、18 的边缘行。以阈值 6 得到的 48 个参考像点辅助三维拟合，仅用于定位下缘。整机计分继续沿用原参考掩膜、固定相机与四支柱排除规则。[原图近景](reference-arcs.png) · [逐点引导位置及阈值读数](reference-arcs.json) · [v412 旧标注近景](../v412-underbody-loop-path/reference-loop-peaks.jpg)

两侧镜像回环使用 11 个路径控制点和 40 个法向圆截面。四个端头与腹板搭接 157.59 至 233.91 mm³。两条回环与 13 件支撑的 26 项相交体积均为零。[实际路径与接合](loop-joints.json) · [截面公式](concept-manifest.json)

| 固定参考组 | v412 平均 IoU | v413 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.23660% | 86.24849% |
| 静态七图 | 82.70168% | 82.72098% |
| 接触表十格 | 90.14928% | 90.15173% |

第 150 帧整机 IoU 从 82.08263% 升至 82.13266%。下表沿用全部历史回环标注，统计每组最大偏差占该方位投影屏宽的比例。六组均有改善，五组仍超过 5%。前罩、内衬、翼板和喷口的原有 17 组采样均在 5% 以内，两项合计 18/23 组达标。相邻帧的 47 个喷口跟踪点均值为 5.40 px。[回环对照](visible-loop-edges.png) · [逐点测量](visible-loop-edges.json) · [17 组部件采样](visible-components.json) · [相邻帧跟踪](tracked-edges.json)

| 视频帧 | 回环侧 | v412 | v413 |
| ---: | --- | ---: | ---: |
| 60 | 左 | 15.20% | 14.60% |
| 90 | 左 | 7.06% | 6.81% |
| 120 | 右 | 9.61% | 8.14% |
| 120 | 左 | 8.09% | 7.25% |
| 150 | 右 | 3.73% | 2.95% |
| 180 | 右 | 9.17% | 8.94% |

从保存的 FCStd 和 concept-manifest.json 用 export_saved_drone_meshes.py 重建网格，再用各组 cameras.json 运行 render_drone_concept.py 和 compare_drone_reference.py，可复现固定相机渲染、半透明叠加和轮廓差异。模型保留实测 210 × 160 × 2 mm 平面屏、外挂筒、侧控件、格栅与四根支柱。参考屏曲率、暗部材质和隐藏细节仍限制外观判断。保存读回核对 872 个闭合 STEP 实体，原生四方位显示 697 个可见对象和 72 种颜色。实物装配和承力仍待验证。v413 FCStd · v413 STEP · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [网格重建](mesh-archive.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v414 发布后，v413 基线保留原始标注、回环路径、模型哈希、原生显示记录、逐方位评分和三组总图。
