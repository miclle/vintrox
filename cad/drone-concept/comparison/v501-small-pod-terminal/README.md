# v501 底部小喷口叶片末段

两侧小喷口各保留 14 片叶片。以原口环外侧的局部轴向 37 mm 截面为基准，将下游轴向长度缩至 92.5%。叶片、加强筋和压条共 112 件采用同一变换。28 个端面沿轴线内收 1.14 mm，240 对检查件的最小间隙没有增大。托壳、小喷口外罩、根箍和口环采用 v491 的保存几何。[同尺度局部对照](lower-crops.png) · [保存实体](candidate-check.json) · [接合及端面位移](contacts.json)

| 固定参考 | v491 | v501 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.85094% |
| 静态七图 | 82.97915% | 82.98762% |
| 接触表十格 | 90.92383% | 90.93034% |
| 视频整圈六十方位 | 86.74111% | 86.76078% |

16 个小喷口端面中点的均方根偏差从 5.38 px 降至 4.76 px。第 30 帧最大偏差为 10.32 px，v491 为 10.19 px。静态图 05 的纹理复核相机下，IoU 从 82.54743% 降至 82.52252%。整圈 60 个方位中 50 个改善，第 110 帧回退最多，为 0.05413 个百分点。第 160 帧仍是最低分，为 82.13005%。[端面取点](terminal-spacing.json) · [静态复核](still-05-camera-audit/still-05-comparison.png) · [整圈评分](dense-video-audit/comparison-report.json) · [第 110 帧](dense-video-audit/orbit-110-comparison.png) · [第 160 帧](dense-video-audit/orbit-160-comparison.png)

原 140 个前罩、翼板和大喷口取点覆盖 17 组，最大偏差仍为投影屏宽的 4.83%。底部回环 96 点覆盖 6 组，5 组达标。第 60 帧 (651, 693) 的左回环偏差仍为 7.94%。容差圆内穿过左回环的 18 条射线均先命中小喷口外罩。[部件轮廓](current-component-contours.json) · [回环轮廓](visible-loop-edges.json) · [遮挡复测](loop-occlusion-neighborhoods.json)

保存模型保留四根支柱、实测 210 × 160 × 2 mm 平面屏、外挂筒、屏幕侧控件和格栅。FreeCAD 原生显示核对了 667 个可见对象，彩色 STEP 核对了 888 个闭合实体和 74 种漫反射颜色。参考曲面屏、不可观察区域与实物装配仍有验证限制。[几何读回](readback-verification.json) · [原生预览](native-display/v501-isometric.png) · [STEP 颜色](step-colors.json)

从仓库根目录运行本包的 `rebuild.py`。将仓库 `tools` 和 FreeCAD 库加入 `PYTHONPATH`，传入 v491 的 `candidate.FCStd` 和新输出目录。按保存模型流程重建网格和三组对照。将 `dense-video-audit/cameras.json` 作为相机输入可重建整圈 60 方位。两组视频及静态图 05 的托壳近景使用 `underbody-cameras.json`，其中橙色为托壳、青色为底盘、粉色为小喷口、绿色为回环。复算原端面标注使用 `tools/measure_drone_pod_petal_spacing.py`。独立 STEP 读回使用本包的 `verify.py`，依次传入基线、候选 FCStd、候选 STEP 和报告路径。[视频十方位](video-comparison/comparison-board.png) · [静态七图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [重建流程](../../../../docs/drone-overlay-comparison.md)

独立从 v491 重建 v501，669 份 BRep 和 667 条网格对象记录一致。27 个固定参考视角的逐图指标与解码后的 RGBA 像素一致。新保存文档和 PNG 文件的二进制哈希各自记录。[独立重建核对](reproduction-check.json)

第 110、140、150、160、170 帧另外复核了喷口、提手端部和暗区的差异。第 160 帧的 58,788 个 CAD 独有前景中，有 993 个位于弱参考包络 4 px 以远。[五方位复核](dense-video-audit/rear-edged-audit/README.md)
