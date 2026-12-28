# Drone 当前外观模型

当前模型保留四根支柱、外挂筒、屏幕侧控件和格栅，用于外观和原型布局评审，尚非可制造外壳。后续按实物测绘、装配及使用需求调整。[八方位总览](../cad/renders/orbit-board.png) · [固定相机对照](../cad/comparison/README.md)

## 当前交付

- FreeCAD 模型 [vintrox.FCStd](../cad/vintrox.FCStd)
- STEP 导出 [vintrox.step](../cad/vintrox.step)
- [当前模型清单](../cad/concept-manifest.json)和[保存读回报告](../cad/readback-verification.json)
- [主图](../cad/renders/hero.png)和[八方位总览](../cad/renders/orbit-board.png)，校验信息见[展示清单](../cad/renders/render-manifest.json)
- 667 个可见对象、888 个 STEP 闭合实体、74 种颜色和 4 个保存显示方位
- 实测平面屏 `210 × 160 × 2 mm`，可视区 `200 × 150 mm`

从仓库根目录运行 `python3 tools/verify_drone_current_delivery.py` 可复核保存读回、实体、导出、颜色、预览、固定相机和参考输入哈希。校验输出 JSON，不写入仓库。如需保存报告，可运行 `python3 tools/verify_drone_current_delivery.py > /tmp/vintrox-delivery-verification.json`。物理打印、装配、声学、电气和热验证仍未完成，曲面屏效果及不可观察细节不宣称完全一致。

## 复现与限制

比较过程使用真实 CAD 渲染和固定相机，在 `cad/comparison/` 保留固定相机、评分报告和对比总图，另有视频整圈 60 方位审计。逐视角渲染、叠加和差异图可从保存模型按[复现步骤](drone-overlay-comparison.md)生成。不得通过图像变形、逐件省略或更换参考相机来提高分数。模型零件颜色属于保存的 FreeCAD 显示属性，验证脚本会检查原生显示读回。

正式 STEP 用 FreeCAD 图形模式的 `ImportGui.export` 写入可见零件的颜色。重新导入后，888 个实体均匹配源模型中对应实体的漫反射颜色，共 74 种。验证按实体体积与质心配对，并检查导入对象的表面材质。[逐实体核验结果](../cad/comparison/step-colors.json)

### 2026-12-28 外观迭代状态

已对主机比例和刚性位移候选进行固定相机筛选。主机下移 `0.5 mm` 的候选通过 667 个可见对象、888 个实体和 74 色的彩色 STEP 读回，并完成视频十方位、静态七图、接触表十格和整圈 60 方位共 87 个视角的真实 CAD 审计。该候选的整组视角均值只比 v508 提高约 `0.012` 个百分点，静态参考图组下降约 `0.032` 个百分点，因此仍保留 v508 正式文件。前罩下移 `1 mm` 与后部后移 `2 mm` 的局部候选将静态图组再拉低约 `0.105` 个百分点，也未提升。比例 z 变换候选的 STEP 读回偏差超过当前严格阈值，未提升。[候选筛选记录](../cad/comparison/candidate-screening-2026-12-28/)

本轮没有采用新的几何候选。对象级位移扫描的最佳结果只比 v508 子集基线高约 0.01 个百分点，未达到可以替换模型的证据强度。正式 87 视角审计改正了参考掩膜分割，将固定阈值设为 `max(RGB)>10`，并保留原 `RGB>18` 的保守结果归档。新分割下 87 视角加权 IoU 为 91.16440%，视频整圈均值为 91.24054%；原保守分割的加权值为 87.00290%。这项分割修正没有改变 CAD、相机或部件排除规则，不能解读为几何尺寸已经完全一致。[87 视角审计](../cad/comparison/formal-87-audit.json) · [保守基线](../cad/comparison/conservative-th18-2026-12-28/)

可用独立 FreeCAD 进程从保存的 FCStd 重建彩色 STEP。运行以下命令后，导出文件、读回报告和截图位于 `$work/export`。

```sh
work=$(mktemp -d)
env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="$TMPDIR" QT_QPA_PLATFORM=cocoa \
  VINTROX_FCSTD="$PWD/cad/vintrox.FCStd" \
  VINTROX_STEP_DIR="$work/export" /Applications/FreeCAD.app/Contents/MacOS/FreeCAD \
  --safe-mode --user-cfg "$work/user.cfg" --system-cfg "$work/system.cfg" \
  "$PWD/tools/export_drone_colored_step.FCMacro"
```
