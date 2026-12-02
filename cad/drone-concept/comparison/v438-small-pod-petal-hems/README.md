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
