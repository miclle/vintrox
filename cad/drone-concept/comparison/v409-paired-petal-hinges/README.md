# v409 喷口叶片铰链角

第 1、3、5、11 号叶片以各自铰链为轴转动 4°。每片的本体、折边、边轨、铰链等九个对象一起旋转，共调整 36 件。四片与喷口壳体、口环仍有接触。四根支柱、外挂筒、屏幕侧控件、格栅和实测平面屏均保留。[角度与接合记录](hinges.json)

| 固定参考组 | v408 平均 IoU | v409 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.29969% | 86.28611% |
| 静态七图 | 82.70208% | 82.68986% |
| 接触表十格 | 90.13135% | 90.12898% |

第 60 帧的喷口最大偏差由屏宽的 8.42% 降至 7.30%，第 90 帧由 5.37% 降至 4.56%。17 组部件采样有 13 组达标。静态图 04 从 4.28% 增至 4.82%，静态图 05 为 5.73%。第 48 至 72 帧的 47 个跟踪点由平均 4.51 px 增至 4.53 px。采用该版依据两处主要部件轮廓改善，三组整机 IoU 均有小幅回落。[部件测量](visible-components.json) · [相邻帧原始记录](tracked-edges.json)

在 FreeCAD 中重开 FCStd 可见 697 个对象、72 种颜色。独立读回 STEP 得到 872 个闭合实体。屏幕本体为 210 × 160 × 2 mm，可视区为 200 × 150 mm。参考曲面和不可见细节保留为外观近似。[保存读回](readback-verification.json) · [原生四方位](native-display/native-display-verification.json)

复算使用本目录 FCStd 和 concept-manifest.json，经项目工具 export_saved_drone_meshes.py 导出 [清单](mesh-archive.json) 对应网格。将网格、FCStd 和各组 cameras.json 交给 render_drone_concept.py，再运行 compare_drone_reference.py。评分沿用原相机和四支柱排除规则。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v409 已作为比较基线归档，保留固定相机、评分、对照总图和原生显示证据。当前逐图证据和可下载模型见 [v410 正式包](../v410-wing-and-nozzle/README.md)。
