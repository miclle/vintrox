# Drone 外形评审草模

当前外观评审模型为 **v507**。红翼后缘中段内收最多 0.75 mm。四根支柱、外挂筒、屏幕侧控件和格栅均保留。[正式比较包](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/README.md)

v450 回环半径筛选只改变两根装饰性底部线束的截面，候选 `2.8 mm` 和 `3.2 mm` 均通过保存读回与支柱保护检查，但固定视频十方位 IoU 分别降至 86.78960% 和 86.76817%，未替换 v449。候选证据和可见性修复记录见 [v450 筛选包](../cad/drone-concept/comparison/v450-underbody-loop-radius-study/README.md)。

v451 喷口中段深度筛选减少 `2 mm`、`3 mm`、`4 mm` 的视频 IoU 均略有提升，但静态七图均回退，未替换 v449。逐视角结果见 [v451 筛选包](../cad/drone-concept/comparison/v451-nozzle-depth-study/README.md)。

视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 86.88696%、83.00680% 和 90.97338%。前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 7.94%。视频整圈 60 方位均值为 86.80342%，距 90% 还有 3.20 个百分点。 [回环复测](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/visible-loop-edges.json)

## 当前交付

- FreeCAD 模型 [vintrox-drone-concept.FCStd](../cad/drone-concept/vintrox-drone-concept.FCStd)
- STEP 导出 [vintrox-drone-concept.step](../cad/drone-concept/vintrox-drone-concept.step)
- [当前模型清单](../cad/drone-concept/concept-manifest.json)和[保存读回报告](../cad/drone-concept/readback-verification.json)
- 九张展示图和 12 秒转台。转台按保存几何的投影包络统一取景，96 个方位均留出至少 5% 的画面边距，见 [渲染清单](../cad/drone-concept/renders/render-manifest.json)
- 667 个可见对象、888 个 STEP 闭合实体、74 种颜色和 4 个保存显示方位
- 实测平面屏 `210 × 160 × 2 mm`，可视区 `200 × 150 mm`

从仓库根目录运行 `python3 tools/verify_drone_current_delivery.py` 可复核保存读回、实体、导出、颜色、媒体、固定相机和参考输入哈希。物理打印、装配、声学、电气和热验证仍未完成，曲面屏效果及不可观察细节不宣称完全一致。

## 复现与限制

比较过程使用真实 CAD 渲染和固定相机，保存 10 个视频方位、7 张静态图和 10 个接触表方位的并排对照、叠加、边缘和差异图。独立原始渲染可从保存模型重建。不得通过图像变形、逐件省略或更换参考相机来提高分数。模型零件颜色属于保存的 FreeCAD 显示属性，验证脚本会检查原生显示读回。

正式 STEP 用 FreeCAD 图形模式的 `ImportGui.export` 写入可见零件的颜色。重新导入后，888 个实体均匹配源模型中对应实体的漫反射颜色，共 74 种。验证按实体体积与质心配对，并检查导入对象的表面材质。[逐实体核验结果](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/step-colors.json)

可用独立 FreeCAD 进程从保存的 FCStd 重建彩色 STEP。运行以下命令后，导出文件、读回报告和截图位于 `$work/export`。

```sh
work=$(mktemp -d)
env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="$TMPDIR" QT_QPA_PLATFORM=cocoa \
  VINTROX_FCSTD="$PWD/cad/drone-concept/vintrox-drone-concept.FCStd" \
  VINTROX_STEP_DIR="$work/export" /Applications/FreeCAD.app/Contents/MacOS/FreeCAD \
  --safe-mode --user-cfg "$work/user.cfg" --system-cfg "$work/system.cfg" \
  "$PWD/tools/export_drone_colored_step.FCMacro"
```

v408 喷口试作对 12 组叶片分别施加镜像约束的铰链转角，检查了 108 个对象。第 48 至 72 帧的 47 个跟踪点平均偏差从 4.51 px 降至 4.23 px，但第 60 帧的最大喷口偏差仍为屏宽的 8.44%，第 180 帧由 5.01% 增至 5.45%。静态图 05 的参考点 (139, 543) 原先距第 6 号边轨 7.81 px，调整后最近的叶片边界落在叶片本体，距离增至 17.03 px。正式交付继续采用 v408。近景中青圈为参考点，橙圈为各模型最近的可见叶片边界。[试作参数与逐组复测](../cad/drone-concept/comparison/v408-petal-hinges/measurement.json) · [固定相机近景](../cad/drone-concept/comparison/v408-petal-hinges/still-05.png)

只将第 5、11 号镜像叶片各转动 4° 后，第 60 帧最大偏差降至 7.30%，静态图 04 从 4.28% 增至 4.82%，静态图 05 为 5.73%。七帧跟踪均值由 4.51 px 增至 4.55 px。两片叶片与喷口壳和口环的间隙均为 0 mm。[双叶试作复测](../cad/drone-concept/comparison/v408-petal-hinges/pair-5-11.json)

以 v409 为基线，右翼绕安装座中心旋转后，第 180、210 帧的最大偏差分别为 4.26%、4.49%。增加 1051 个外缘对应点后，这两处偏差相同，视频十方位平均 IoU 从双视角试作的 86.18539% 提高到 86.25483%，仍低于 v409 的 86.28611%。另用 53 个喷口采样点筛查 159 个刚性姿态，零位复现了原有逐点距离。[右翼近景](../cad/drone-concept/comparison/v409-wing-and-nozzle-study/wing-frame-210.png) · [安装角及测量](../cad/drone-concept/comparison/v409-wing-and-nozzle-study/mount-study.json) · [喷口姿态筛查](../cad/drone-concept/comparison/v409-wing-and-nozzle-study/nozzle-pose-screening.json)

v410 的第 60 帧参考像点 (291, 648) 的 RGB 为 (1, 0, 0)，距按既定阈值提取的参考外边界 9.22 px，接近该视角 5% 屏宽的 8.91 px。静态图 05 的 (199, 648) 距参考外边界 1.41 px，距可见 CAD 叶片边界 14.14 px。两点仍计入正式评分。近景首行为视频、次行为静态图，从左至右为参考、同尺度 CAD 和带标记的参考；青圈为原采样点，橙圈为最近的可见 CAD 叶片边缘。[两视角近景](../cad/drone-concept/comparison/v410-petal-reference/fold-comparison.jpg) · [逐点像素与距离](../cad/drone-concept/comparison/v410-petal-reference/reference-pixels.json)
