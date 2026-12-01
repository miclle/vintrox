# Drone 参考叠加与迭代

## 当前正式版本 v412

`v412-underbody-loop-path` 是当前外观评审入口。模型依据视频和静态参考修订了两侧底部回环的路径和截面，并保留四根支柱、单侧外挂筒、屏幕侧控件、格栅和轮心标记。比较过程使用保存后的真实 FreeCAD 几何，沿固定相机生成渲染、半透明叠加、差异图和轮廓 IoU。

| 参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 原始旋转视频 | 10 | 86.23660% |
| 独立静态图 | 7 | 82.70168% |
| 十格接触表 | 10 | 90.14928% |

原有 17 组部件采样均在投影屏宽的 5% 以内。加上六组回环观测，共 18/23 组达标，视频整圈 IoU 距 90% 还差 3.76 个百分点。接触表达到 90% 只表示该参考组的平均分，不替代视频整圈目标。

## 可复现流程

1. 使用 `cad/drone-concept/comparison/cameras.json`、`still-cameras.json` 和 `contact-sheet-cameras.json` 固定相机与参考帧。
2. 从保存的 `cad/drone-concept/vintrox-drone-concept.FCStd` 生成真实 CAD 三角网格和渲染，不使用非刚性图像变形，也不省略参与评分的部件。
3. 将 CAD 渲染与对应参考帧生成 50% 透明叠加、边缘图、差异图和逐视角轮廓 IoU。
4. 用 `python3 tools/verify_drone_current_delivery.py` 校验 FCStd、STEP、颜色、可见性、参考输入哈希、媒体、相机和比较报告的一致性。

完整证据位于 [v412 正式比较包](../cad/drone-concept/comparison/v412-underbody-loop-path/README.md)。四根支柱按既定规则从主轮廓评分中排除，但仍需检查实体和可见性。屏幕继续使用实测平面 `210 × 160 × 2 mm`，参考曲面屏和不可观察内部细节仍属于外观限制。
