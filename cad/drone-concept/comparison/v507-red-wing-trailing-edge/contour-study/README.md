# v506 跨方位轮廓诊断与红翼试作

从 60 个等间隔方位中对 CAD 前景取样。按 5 px 网格选择距正式参考前景超过 3 px 的样本，共 39,017 条射线。38,960 条命中保存网格。将第一个交点投回前后各三个方位，并检查新视角中的遮挡和掩膜距离。原方位与至少两个邻方位均可见且超出掩膜的样本，在正式掩膜、弱亮度掩膜和弱掩膜填孔外缘中分别有 28,990、10,668 和 4,295 个。

弱亮度掩膜采用 RGB 最大通道值大于 6，闭运算并保留与正式前景连通的区域。进一步填孔所得外缘用于辅助人工判断。前罩内衬和大小喷口的样本中仍有可见的暗面及喷口口内。红翼后缘在视频两侧均有可辨认的实体边缘。前罩上缘、底部回环和左下喷口在局部近景留有待校核差异。[逐方位和零件统计](cross-view.json) · [红翼](wings.png) · [前罩](brow.png) · [回环](loops.png) · [喷口](nozzles.png) · [主壳](shell.png)

就红翼后缘中段的世界 Y 坐标试裁 2 mm 与 4 mm，两端渐收至原轮廓。两版在 18 个固定方位的等权 IoU 分别增加 0.03914 和 0.07561 个百分点。第 100、250 帧均小幅回退。直接裁切为两块薄板各新增四项 OCCT 高级检查错误，淘汰这两种直接裁切模型。后续试作先按保存轮廓重建薄板，再裁切至相同的截面。[2 mm 逐方位](trim-2-score.json) · [4 mm 逐方位](trim-4-score.json) · [重建入口](../rebuild.py)

复现时从仓库根目录运行，并将 `base_work` 指向从 v506 保存 FCStd 生成的密集视频渲染目录。该目录包含 `meshes.json`、`dense-renders/` 和 `dense-comparison/reference-frames/`。归档使用与 v506 交付相同的正式相机和掩膜。诊断生成的弱掩膜仅用于定位边缘，正式评分依然使用原始亮度阈值。

```sh
audit=cad/drone-concept/comparison/v507-red-wing-trailing-edge/contour-study
fc=/Applications/FreeCAD.app/Contents/Resources
bl=/Applications/Blender.app/Contents/MacOS/Blender
work=$(mktemp -d)
"$fc/bin/python" "$audit/prepare.py" "$work" "$base_work"
"$bl" -b --factory-startup --python-exit-code 1 --python "$audit/trace.py" -- "$work" "$base_work"
"$fc/bin/python" "$audit/board.py" "$work" "$base_work"
```

按保存边界重建薄板的 4 mm 试作通过保存实体与彩色 STEP 核对，整圈均值由 86.79212% 升至 86.84636%。第 30 帧沿用原红翼 24 点标注，最大误差由 3.61 px 增至 8.60 px，相当于投影屏宽的 9.79%。正式基线保留 v506，0.75 mm 试作在同一组原取点复测为 4.10%。[4 mm 整圈结果](planar-4/dense/comparison-report.json) · [4 mm 逐点结果](planar-4/current-component-contours.json) · [0.75 mm 红翼原取点](wing-frame30-0p75.json)
