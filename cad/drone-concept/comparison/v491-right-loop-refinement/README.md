# v491 右侧底部回环

以 v485 的右回环保存几何为输入，绕两个接合端的名义横向位置 X = 44.5 mm 沿 X 缩至 86%。此前 v486 使用 92%。86% 与 88% 两档采用相同固定相机复测。右回环在第 120 帧的最大偏差分别为屏宽的 4.38% 和 4.21%，第 150 帧均为 1.55%。选用三组整机评分均较高的 86%。[几何参数](candidate-check.json) · [局部偏差](visible-loop-edges.json) · [88% 试作](scale-0.88/visible-loop-edges.json)

| 固定参考 | v486（92%） | 88% 试作 | v491（86%） |
| --- | ---: | ---: | ---: |
| 视频十方位 | 86.82252% | 86.82600% | 86.82730% |
| 静态七图 | 82.97495% | 82.97782% | 82.97915% |
| 接触表十格 | 90.91713% | 90.92239% | 90.92383% |

另十个视频中间方位的平均 IoU 从 86.69489% 升至 86.70109%。前罩、翼板和喷口叶片的 140 个取点覆盖 17 组，各组均达到 5% 要求，最大偏差 4.83%。底部回环 96 个取点覆盖 6 组，5 组达标。第 60 帧左回环最大偏差仍为 7.94%。四根支柱在发布模型和展示渲染中均可见，整机比较沿用既定的支柱排除规则。[部件取点](current-component-contours.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [中间方位](intermediate-video-views/comparison-board.png)

独立导出与保存读回核对了 667 个可见对象、888 个闭合实体和 74 种颜色。右回环与腹板的搭接为 518.53 mm³，与中央支撑座和右后支柱的交叠体积均为零。保留实测 210 × 160 × 2 mm 平面屏、单侧外挂筒、屏幕侧控件和格栅。参考曲面屏和遮挡细节仍限制比较。打印、整机装配和声学仍待实物验证。[几何读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [STEP 颜色](step-colors.json)

从仓库根目录运行 v486 比较包的 `rebuild.py`，将仓库的 `tools` 和 FreeCAD 的 Python 库加入 `PYTHONPATH`，依次传入 v485 的 `candidate.FCStd`、新输出目录及比例 `0.86`。用 `tools/restore_candidate_display.py` 恢复保存显示资源，再按现行流程从保存模型重建网格和比较。独立网格导出与候选比较使用的网格 SHA-256 相同。[构建脚本](../v486-right-loop-width/rebuild.py) · [v485 输入](../v485-small-pod-pose/candidate.FCStd) · [对照复现](../../../../docs/drone-overlay-comparison.md)

第 60 帧 (651, 693) 的 5% 容差圆有 18 条射线穿过左回环，均先碰到左小喷口外罩。将参考视频邻帧估计的三组位置与 v491 保存实体计算最小距离，距外罩 0.26–0.93 mm，距左回环 53.25–55.23 mm。两项证据支持复核标注归属。正式报告继续纳入原始 96 点及 7.94% 偏差。[像素射线](loop-occlusion-neighborhoods.json) · [实体距离](loop-reference-distances.json) · [参考邻帧深度](../v484-petal-profile-repair/loop-reference-depth.json)

## 视频外缘复核

在十个固定视频方位，CAD 独有前景共 412,628 px。其中 13,446 px 位于弱亮度参考包络 4 px 之外。将这些区域全部修正，并假设补齐所有缺失参考前景，推算的平均 IoU 为 88.70%。正式视频均值为 86.82730%。第 60 和 210 帧的小喷口端部同时有多出和缺失区域，第 270 帧前罩侧缘有一条连续缺口。第 0 帧的前罩内衬和第 180 帧的控制条差异仍受暗材质影响。[六帧同尺度近景](boundary-crops.png) · [逐帧报告](boundary-sensitivity.json)

从保存模型重建视频渲染，放在临时目录的 `video-renders/`。将本包的 `boundary-id-cameras.json` 复制为该目录的 `region-cameras.json`，用 `tools/render_drone_object_ids.py` 渲染至 `region-ids/`。用 FreeCAD 随附 Python 调用 `measure-boundary-sensitivity.py` 并依次传入临时目录和本比较包路径，可复算逐帧报告。

接触表和对应视频帧采用相同相机、相同 470 × 400 px 分辨率时，两份参考的掩膜平均 IoU 为 96.71%。同一 CAD 渲染对视频为 89.33%、对接触表为 90.92%。用 `measure-matched-source-masks.py` 可复算，依次传入空临时目录、本包目录和按接触表相机生成的 CAD 原始渲染目录。[来源对照](matched-source-masks.json)

第 60 帧邻帧深度已从原视频重新估算，逐窗口结果与 v484 的记录一致。整圈掩膜约束在 5% 容差圆内找到可与 60 个前景掩膜相容的三维采样位置。该检查只约束投影范围，像点归属仍以邻帧外观和保存模型的遮挡证据判断。 [复算输入](loop-depth-points.json) · [邻帧深度复算](recomputed-loop-reference-depth.json) · [整圈掩膜约束](left-loop-orbit-masks.json)

侧插座和状态板的暗区像素已结合保存实体和原参考点复查。插座口沿最大偏差为投影屏宽的 3.16%，状态标记最大为 2.57%。[保存读回及接合](side-recess-readback/README.md)

后喷口凹舱保存读回通过。六个空隙探针均无实体交叠，四个侧壁探针均命中内衬。青色框、后检修板和下斜面与内衬的测量间隙均为 0 mm。四根支柱与 v485 的保存实体体积对称差均为零。复现使用 `tools/measure_drone_rear_cavity.py`，以 v485 的保存 FCStd 作为 `--baseline-model`。[凹舱读回](rear-cavity-readback.json)
