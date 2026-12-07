# Drone 外形评审草模

**v508 是 VINTROX Drone 的外观基线**，不再为了提高参考评分单独迭代。它保留四根支柱、外挂筒、屏幕侧控件和格栅，是后续原型布局的外形参考，尚非可制造外壳。[正式比较包](../cad/comparison/README.md)

视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 86.89937%、83.00910% 和 90.99348%。前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 7.94%。视频整圈 60 方位均值为 86.82083%，距 90% 还有 3.18 个百分点。[回环复测](../cad/comparison/visible-loop-edges.json)

## 当前交付

- FreeCAD 模型 [vintrox.FCStd](../cad/vintrox.FCStd)
- STEP 导出 [vintrox.step](../cad/vintrox.step)
- [当前模型清单](../cad/concept-manifest.json)和[保存读回报告](../cad/readback-verification.json)
- [主图](../cad/renders/hero.png)和[八方位总览](../cad/renders/orbit-board.png)，校验信息见[展示清单](../cad/renders/render-manifest.json)
- 667 个可见对象、888 个 STEP 闭合实体、74 种颜色和 4 个保存显示方位
- 实测平面屏 `210 × 160 × 2 mm`，可视区 `200 × 150 mm`

从仓库根目录运行 `python3 tools/verify_drone_current_delivery.py` 可复核保存读回、实体、导出、颜色、预览、固定相机和参考输入哈希。校验输出 JSON，不写入仓库。如需保存报告，可运行 `python3 tools/verify_drone_current_delivery.py > /tmp/vintrox-v508-delivery-verification.json`。物理打印、装配、声学、电气和热验证仍未完成，曲面屏效果及不可观察细节不宣称完全一致。

## 复现与限制

比较过程使用真实 CAD 渲染和固定相机，在 `cad/comparison/` 保留固定相机、评分报告和对比总图，另有视频整圈 60 方位审计。逐视角渲染、叠加和差异图可从保存模型按[复现步骤](drone-overlay-comparison.md)生成。不得通过图像变形、逐件省略或更换参考相机来提高分数。模型零件颜色属于保存的 FreeCAD 显示属性，验证脚本会检查原生显示读回。

正式 STEP 用 FreeCAD 图形模式的 `ImportGui.export` 写入可见零件的颜色。重新导入后，888 个实体均匹配源模型中对应实体的漫反射颜色，共 74 种。验证按实体体积与质心配对，并检查导入对象的表面材质。[逐实体核验结果](../cad/comparison/step-colors.json)

可用独立 FreeCAD 进程从保存的 FCStd 重建彩色 STEP。运行以下命令后，导出文件、读回报告和截图位于 `$work/export`。

```sh
work=$(mktemp -d)
env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="$TMPDIR" QT_QPA_PLATFORM=cocoa \
  VINTROX_FCSTD="$PWD/cad/vintrox.FCStd" \
  VINTROX_STEP_DIR="$work/export" /Applications/FreeCAD.app/Contents/MacOS/FreeCAD \
  --safe-mode --user-cfg "$work/user.cfg" --system-cfg "$work/system.cfg" \
  "$PWD/tools/export_drone_colored_step.FCMacro"
```
