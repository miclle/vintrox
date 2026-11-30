# Drone 外形评审草模

当前外观评审模型为 **v407**。它以 `references/alexander-shevchuk-drone` 的图片和 `video-cam.mp4` 为参考，保留四根新增支柱、单侧外挂筒、屏幕侧控件和格栅，并对金色右翼前缘做了最近一轮真实 CAD 修订。模型、固定相机、透明叠加和轮廓差异证据见 [v407 正式比较包](../cad/drone-concept/comparison/v407-wing-leading-edge/README.md)。

视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 **86.21960%**、**82.67596%** 和 **90.07413%**。主要部件投影偏差 5% 与视频整圈 90% 目标仍未达成。临时回环候选均低于 v407，未写回正式模型。

## 当前交付

- FreeCAD 模型 [vintrox-drone-concept.FCStd](../cad/drone-concept/vintrox-drone-concept.FCStd)
- STEP 导出 [vintrox-drone-concept.step](../cad/drone-concept/vintrox-drone-concept.step)
- 九张展示图和 12 秒转台，见 [渲染清单](../cad/drone-concept/renders/render-manifest.json)
- 697 个可见对象、872 个 STEP 闭合实体、72 种颜色和 4 个原生显示方位
- 实测平面屏 `210 × 160 × 2 mm`，可视区 `200 × 150 mm`

从仓库根目录运行 `python3 tools/verify_drone_current_delivery.py` 可复核保存读回、实体、导出、颜色、媒体、固定相机和参考输入哈希。物理打印、装配、声学、电气和热验证仍未完成，曲面屏效果及不可观察细节不宣称完全一致。

## 复现与限制

比较过程使用真实 CAD 渲染和固定相机，保存 10 个视频方位、7 张静态图和 10 个接触表方位的原始渲染、叠加、边缘和差异图。不得通过图像变形、逐件省略或更换参考相机来提高分数。模型零件颜色属于保存的 FreeCAD 显示属性，验证脚本会检查原生显示读回。
