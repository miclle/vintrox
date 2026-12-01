# v410 右翼安装角与后喷口高度

以 v409 为基线，绕原安装座中心旋转右翼八件实体，并将后喷口及低音占位组件整体下移 1 mm。右翼安装座和轮毂保持接触，后喷口与壳体的 11 处接合均保有相交体积。四根支柱、外挂筒、屏幕侧控件、格栅和实测平面屏均保留。[安装座参数](wing-mount.json) · [喷口接合测量](nozzle-height.json)

| 固定参考组 | v409 平均 IoU | v410 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.28611% | 86.23077% |
| 静态七图 | 82.68986% | 82.67023% |
| 接触表十格 | 90.12898% | 90.07519% |

17 组部件采样中 15 组达到投影屏宽 5% 的目标。右翼第 210 帧由 6.43% 降至 4.49%，第 180 帧喷口由 5.01% 降至 4.26%。第 60 帧喷口由 7.30% 降至 6.18%，静态图 05 由 5.73% 增至 6.55%，两处仍超标。第 48 至 72 帧的 47 个跟踪点由平均 4.53 px 降至 4.51 px。选择该版依据是新达标的两个部件方位，三组整机平均 IoU 均有回落。[部件测量](visible-components.json) · [相邻帧跟踪](tracked-edges.json)

从保存的 v410 FCStd 和 concept-manifest.json 运行项目的 export_saved_drone_meshes.py 重建网格，用每组 cameras.json 运行 render_drone_concept.py 和 compare_drone_reference.py。继续沿用四支柱排除规则。原生四方位显示 697 个可见对象、72 种颜色，独立读回 v410 STEP 得到 872 个闭合实体。实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm，参考曲面和遮挡后的细节仍属于外观近似。[网格校验](mesh-archive.json) · [原生显示](native-display/native-display-verification.json) · [读回](readback-verification.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v411 发布后，当前目录保留 v410 的参数、哈希、逐图报告、三组总图和原生显示记录。
