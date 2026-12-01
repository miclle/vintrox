# v420 右侧金色翼板纵脊

第 120 帧的金色翼板侧缘有一片连续的参考轮廓位于原 CAD 以外，从上向下逐渐加宽。按固定相机投影，该区域共有 1,889 px。调整整片翼板的试作仅覆盖其中 3 px，还使第 180 帧右翼边缘的最大偏差从投影屏宽的 4.26% 增至 4.50%。因此将改动收窄到内侧的纵脊实体。

在纵脊上下端分别调整横向和前后位置，保持纵脊与翼板内侧面板及轮毂座接触。较大的三组位移使纵脊与轮毂座脱开，采用全量位移的四分之一。保存读回后重新渲染，第 120 帧在上述区域补回 478 px，第 240 帧在另一片缺口中补回 72 px，第 90 帧的主要缺口仍在。第 120 帧整图同时新增 26 个参考轮廓以外的像素。[翼缘原图与前后差异](spine-crops.png) · [逐帧像素](wing-missing-pixels.json) · [几何变换和接触检查](wing-spine-joints.json) · [位移筛选](spine-screen.json)

| 固定参考组 | v419 平均 IoU | v420 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.36525% | 86.38202% |
| 静态七图 | 82.76814% | 82.76728% |
| 接触表十格 | 90.35089% | 90.36535% |

23 组既有部件轮廓中 21 组达到投影屏宽 5% 目标。第 60 帧左回环偏差 13.58%，第 180 帧右回环偏差 6.92%。两组的全部历史标注均计分。实测平面屏、四根支柱、外挂筒、屏幕侧控件和格栅均保留。参考屏曲率、暗处和遮挡仍限制对照。[回环](visible-loop-edges.json) · [其他部件](visible-components.json) · [相邻帧喷口跟踪](tracked-edges.json)

用 export_saved_drone_meshes.py 从 FCStd 和 concept-manifest.json 导出网格，按各组 cameras.json 运行 render_drone_concept.py 与 compare_drone_reference.py，可重建真实渲染、透明叠加和差异图。整机轮廓沿用四支柱排除规则。STEP 读回有 872 个闭合实体，FreeCAD 四个原生视角核对 697 个可见对象和 72 种颜色。实物装配仍待验证。v420 FCStd · v420 STEP · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v421 发布后，v420 保留读回报告、模型哈希、相机、三组总图、逐方位评分和局部试作记录。
