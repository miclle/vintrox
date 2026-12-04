# v484 喷口叶片轮廓修复

以 v455 的保存模型为基线，恢复 v449 的喷口叶片轮廓，保留第 2 号叶片及附件的 v455 几何。把第 8 号叶片本体中重叠的两个闭合实体做布尔合并。共替换 99 个对象。四根支柱、实测平面屏、外挂筒、屏幕侧控件、格栅、喷口外壳和小喷口肋沿用 v455。

| 参考组 | 方位数 | v455 | v484 | 差值 |
| --- | ---: | ---: | ---: | ---: |
| 原始旋转视频 | 10 | 86.87544% | 86.81139% | −0.06406 个百分点 |
| 独立静态图 | 7 | 83.03636% | 82.95864% | −0.07772 个百分点 |
| 十格接触表 | 10 | 90.92498% | 90.90789% | −0.01710 个百分点 |

前罩、翼板和喷口叶片的 17 组既定观测共 140 个点，由 13/17 组达标改善为 17/17 组，最大偏差从投影屏宽的 9.93% 降至 4.83%。本次优先采用达到 5% 采样目标的版本，视频整圈平均 IoU 距离 90% 还有 3.19 个百分点。取点覆盖可观察的局部边缘。实测平面屏为 210 × 160 × 2 mm，参考曲面屏和遮挡细节仍限制比对。[逐点偏差](current-component-contours.json) · [视频对照](video-comparison/comparison-board.png) · [静态图对照](stills-comparison/comparison-board.png) · [接触表对照](sheet-comparison/comparison-board.png)

独立读回复核 667 个可见零件、888 个有效闭合实体，140 处叶片相关接触测量均未发现间隙回退。FreeCAD 原生视图和 STEP 导入均核对了 74 种漫反射颜色，STEP 逐实体匹配位置、体积和颜色。体积相对误差约 4.15 × 10⁻⁷。验证限于保存几何、显示和导出，制造与整机装配仍待实测。[FCStd](candidate.FCStd) · [彩色 STEP](candidate.step) · [读回预览](step-isometric.png) · [几何与接触报告](readback-verification.json)

从 v455 和 v449 的保存 FCStd 运行 `tools/restore_drone_petal_profiles.py`，参数为 `--keep-baseline 2 --fuse-leaf 8`。然后用 `tools/finalize_drone_petal_axial.py` 恢复 v455 的原生显示资源和其余零件 BRep。固定相机及参考输入沿用 v455。预览、比较和逐点测量可从当前保存模型重建。[复现命令](../../../../docs/drone-overlay-comparison.md)

视频 05 整机 IoU 为 82.43%。该方位 CAD 超出参考掩膜的 55,543 个像素中，有 30,003 个位于参考封闭暗区。封闭暗区既可能是材质阴影，也可能是真实开口。外部差异中，右侧底部回环的可见部分占 2,099 个像素。差异归因沿用正式相机和评分掩膜。[视频差异归因图](boundary-regions-board.png) · [逐方位数据](boundary-regions.json)

历史底部回环另测 6 组、96 个取点，其中 5 组进入 5% 容差。第 60 帧左回环在 (651, 693) 处偏差为 17.03 px，占该方位屏宽的 9.56%。5% 容差内的 241 条像素射线中，18 条穿过回环，均先遇到下喷口壳体。[回环逐点结果](visible-loop-edges.json) · [原图与可见轮廓叠加](visible-loop-edges.png) · [像素射线](loop-occlusion-neighborhoods.json)

第 60 帧超差点 (651, 693) 的邻帧视差估计在三个窗口中为 1086–1088 mm。估计点距保存模型的小喷口肋条 0.91–1.22 mm，距左回环 53.25–55.23 mm。邻帧视差与近景均支持复核该点的零件归属。原标注和 9.56% 结果仍保留。[原图与 CAD 近景](reference-outlier-look.png) · [邻帧深度](loop-reference-depth.json) · [保存实体距离](loop-reference-distances.json)

以各方位较小的前景面积除以较大的面积，再对十个方位取平均，可得当前前景面积下的 IoU 上限 89.66%。即便两片掩膜在各方位达到最大可能重合，当前前景面积也不足以达到 90%。视频中的暗材质与真开口仍需逐区辨认，面积差无法直接确定应调整的零件。[前景面积与实际评分](video-comparison/comparison-report.json)
