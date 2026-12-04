# v486 右侧底部回环横向轮廓

在 v485 保存模型的十个固定视频方位中，从超出参考外轮廓 3 px 的 CAD 区域以 7 px 间距取样。1,598 条射线中有 1,588 条命中保存几何。将首个命中点投影回各方位，至少三个方位均超出参考外轮廓 3 px 的样本中，82 个首个命中右回环。参考暗边、相机误差和采样间距会影响归因。[跨方位取样](baseline-cross-view-excess.json)

以右回环两个接合端的名义横向位置 X = 44.5 mm 为基准，将保存曲面沿 X 缩至 92%。试作同时比较了 80% 方案。92% 方案在第 150 帧的右回环最大偏差为屏宽的 1.55%，第 120 帧为 4.00%。80% 方案在第 120 帧达到 4.94%，余量较小，因此选用 92%。几何读回确认腹板搭接 550.90 mm³、与已测支撑件无实体交叠。[逐点报告](visible-loop-edges.json) · [80% 对照](scale-0.80/visible-loop-edges.json) · [读回](readback-verification.json)

| 固定参考 | v485 | v486（92%） | 80% 试作 |
| --- | ---: | ---: | ---: |
| 视频十方位 | 86.81433% | 86.82252% | 86.83172% |
| 静态七图 | 82.97036% | 82.97495% | 82.98341% |
| 接触表十格 | 90.90841% | 90.91713% | 90.92957% |

前罩、翼板和喷口叶片的 140 个取点均在 5% 内，最大偏差为 4.83%。底部回环 6 组中有 5 组达标，第 60 帧左回环仍为 7.94%。排除新增支柱后的整圈 IoU 距 90% 还有 3.18 个百分点。实测平面屏为 210 × 160 × 2 mm，参考曲面屏和遮挡限制了部分边界的判读。[视频叠加](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

FreeCAD 原生保存模型和 STEP 均读回 667 个可见零件对应的 888 个有效闭合实体与 74 种颜色。四根支柱、外挂筒、屏幕侧控件和格栅可见。模型用于外观评审，实际装配待验证。[读回预览](step-isometric.png)

从仓库根目录运行 `rebuild.py` 时，将仓库的 `tools` 和 FreeCAD 的 Python 库加入 `PYTHONPATH`，依次传入 v485 的 `candidate.FCStd`、新输出目录和比例 `0.92`。用 `tools/restore_candidate_display.py` 恢复 v485 的保存显示资源，再从保存模型重建三组固定相机对照。[复现流程](../../../../docs/drone-overlay-comparison.md)

从发布的 FCStd 重建网格并核对哈希。十个视频方位、七张静态图和十格接触表的逐视角前景计数、IoU 和边缘距离均与归档一致。[独立复现记录](reproduction-check.json)

第 60 帧左回环超差点的 5% 容差圆内，仍有 18 条射线穿过回环，且均先遇到小喷口壳体。邻帧视差提示该参考点可能落在小喷口肋条附近。原标注与 7.94% 的偏差继续计入报告。[v486 遮挡复测](loop-occlusion-neighborhoods.json) · [参考邻帧深度](../v484-petal-profile-repair/loop-reference-depth.json)

在当前各方位的参考与 CAD 前景面积固定时，即使取各方位最大可能重合，视频平均 IoU 上限也只有 89.73%。后侧视频 05 的面积比上限为 85.91%。提高视频均值还需要调整投影面积及边界。参考暗材质和真实开口在黑色背景下有重叠表现。[逐方位评分和前景面积](video-comparison/comparison-report.json)

用原视频相机轨道每隔半步取第 15、45 至 285 帧的另十个方位，按固定轨道插值，相机参数沿用原标定。v486 在这十个方位的平均 IoU 从 v485 的 86.68578% 升至 86.69489%，五帧略升、五帧持平。[相机](intermediate-video-views/cameras.json) · [v485 对照](intermediate-video-views/v485/comparison-board.png) · [v486 对照](intermediate-video-views/v486/comparison-board.png)

十个视频方位合计有 412,854 个像素仅见于 CAD 前景，其中 231,653 个位于参考封闭暗区。整圈最低的第 150 帧 IoU 为 82.46%，该帧的 55,309 个 CAD 多出像素中，有 30,003 个位于封闭暗区。封闭暗区还需结合相邻视频方位辨认遮挡、阴影与真实开口。[差异总图](boundary-regions-board.png) · [逐方位计数](boundary-regions.json)

第 150 帧封闭暗区中，按最前方可见 CAD 对象计数，侧插座底座占 2,580 像素、扬声器轴颈占 2,091、顶部凸肋占 1,930。计数采用原固定相机和评分掩膜，遮挡关系来自保存模型。[逐视角零件归因](boundary-regions.json)

v491 发布后，从当前文件树移除 v486 的重复模型、STEP 和逐视角媒体。相机、逐方位评分、对照总图、重建参数和读回证据继续保留。[v491 正式比较包](../v491-right-loop-refinement/README.md)
