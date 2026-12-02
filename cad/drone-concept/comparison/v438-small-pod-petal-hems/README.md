# v438 底部小喷口叶片

两侧小喷口各使用 14 片镜像排列的金属叶片。节距为 25.71°，来自四个视频方位的可见端部。背面被壳体遮住，整圈数量为建模推定。每片的内凹面在端部收口，加强筋和两侧压条结束于折边上方。四帧 16 个参考端面中点到相应 CAD 端面的均方根距离从 v437 的 6.75 px 降至 3.60 px。第 240 帧另行标注的端部轮廓在调整收口后仍有局部退步。[参考图、v437 与两版试作](pod-hem-comparison.png) · [几何与接合检查](pod-hem.json) · [两侧的原始参考取点](../v437-underbody-side-relief/pod-petal-spacing.json)

| 固定相机 | v437 平均 IoU | v438 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.67381% | 86.68313% |
| 静态七图 | 82.82502% | 82.84966% |
| 接触表十格 | 90.74514% | 90.74130% |

四根支柱继续保留。视频第 60 帧左回环原标注点的最大偏差为投影屏宽的 9.56%，23 组部件观测有 22 组达到 5% 目标。实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。参考屏曲率和遮挡结构仍为外观限制。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [回环](visible-loop-edges.json) · [其余部件](visible-components.json)

FCStd 与 STEP 独立读回均为 840 个闭合实体，逐实体体积求和的相对差为 0.000062%。FreeCAD 四方位检查覆盖 665 个可见对象、72 种颜色。叶片、边轨和加强筋距支柱组件的最小间距为 43.15 mm。该间距来自外观模型，实物装配仍待验证。主壳在 v437 已记录的高级布尔检查问题仍待处理。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [读回检查](readback-verification.json) · [颜色与可见性](native-display/native-display-verification.json)

在仓库根目录使用 FreeCAD 自带的 Python 运行以下命令，复测四个方位的叶片端面。输出中每个方位的四个像素偏差对应上文 [逐点读回结果](pod-hem.json) 的同一组参考点。

```sh
fc=/Applications/FreeCAD.app/Contents/Resources
pkg=cad/drone-concept/comparison/v438-small-pod-petal-hems
PYTHONPATH="$fc/lib" "$fc/bin/python" tools/measure_drone_pod_petal_spacing.py "$pkg" /tmp/vintrox-pod-spacing.json
```

## 提手握把端箍试作

视频第 120 帧可见包带与深色端箍的接缝。第 30、210 帧能看到端箍上缘随支臂向下倾斜。试作 A 的矩形端箍在这两帧分别增加 1080、1119 个前景像素，其中只有 55、49 个落在参考前景内。B 调整了端箍颜色与粗糙度。C 将端箍削成斜面，每侧与支臂外侧嵌面新增约 305 mm³ 相交。D 消除了这处相交，握把芯与支臂却出现 9.64 mm 间隙。E 在芯体两端保留半径 5.5 mm 的圆榫，与两臂分别搭接约 692 mm³，外侧嵌面间隙为 1.41 mm。圆榫是外观试作的接合假设，参考图看不到内部结构。

按 v438 可见端箍的相同像素范围比较，E 的十方位平均 RGB 绝对差从 44.91 降至 40.83（通道范围 0–255），六个方位改善。视频平均轮廓 IoU 从 86.68313% 变为 86.67582%，静态图从 82.84966% 变为 82.85173%，接触表从 90.74130% 变为 90.73488%。第 120 帧后缘仍显方直，第 240 帧局部色差仍高于基线，正式模型沿用 v438。五版均以独立保存的 FCStd 复测 27 个固定视角。握把芯在 v438 与 E 的高级布尔检查均报告既有曲面边线问题。[十方位参考与试作对照](handle-cuff-trials.png) · [逐图评分与接合测量](handle-cuff-trials.json)
