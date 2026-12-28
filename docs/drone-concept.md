# Drone 当前外观模型

[FreeCAD 原件](../cad/vintrox.FCStd) · [彩色 STEP](../cad/vintrox.step) · [主图](../cad/renders/hero.png) · [八方位总览](../cad/renders/orbit-board.png) · [参考对照](../cad/comparison/README.md)

模型按用户实测的 210 × 160 × 2 mm 平面屏和指定的 200 × 150 mm 可视区建立比例。四根支柱、单侧外挂筒和螺旋线缆、屏幕两侧控件与格栅都保留。当前模型用于造型与布局评审，内部硬件、制造分件和承力结构尚未完成。

![整机八方位](../cad/renders/orbit-board.png)

## 造型与取舍

- 红翼侧穿孔筒相对[改模前](../cad/comparison/baseline/README.md)放大 13%，单独收紧尾箍、缩短筒盖，保留镜片和灯珠尺寸。开关铭牌与六个字符为 CAD 实体。
- 重新放样两侧小喷口，每个保留 14 片收口叶片。后部大喷口采用偏心椭圆卷边，保留通孔和 12 片叶片。三角警示符号切入实体。喷口下方仍为两根独立回环。
- 调整提手、翼板和天线弧线。前框内缘、肩部一字槽、两侧按钮与格栅、背壳下角分别按近景与转台对照修整。两只扬声器连接筒切出凹座，解除与中心件及锥面的四处重叠。
- 真实面板、可视区与外层装饰罩的几何均未改变。参考显示面可能有曲率，装饰罩只模拟外观。笑脸为模型中的显示示意，无法证明真实屏幕的玻璃、发光和反射效果。

[八轮试作](../cad/comparison/iterations/README.md)保留各轮输入、保存读回、固定视角评分、叠加图和失败原因。正式模型由[参数](../cad/comparison/iterations/hubs/parameters.json)和 FreeCAD 宏对同一个保存基线重建。FCStd 中保留顶层中文命名的实体。要改放样和参数，使用[重建步骤](drone-overlay-comparison.md#从基线重建整套交付)。

## 对照结果

60 方位平均 IoU 为 **91.53863%**，较起点高 0.29809 个百分点，未达到 95%。七张静图均值回退约 0.051 个百分点。选用当前造型是因为外挂筒、侧控、回环和小喷口等多方向局部偏差同时缩小，接合检查通过。前罩、翼板、喷口、侧口沿和回环的 292 个原始测点各组最大偏差均在投影屏宽 5% 内。新增 42 条轨迹中 40 条达标。第 60、180 帧[后壳两处](../cad/comparison/shell-boundaries.png)仍超差。可见亮边和实体外缘并不总是重合。

## 打开模型与颜色

- [原生轴测](../cad/comparison/native-display/vintrox-isometric.png) · [前](../cad/comparison/native-display/vintrox-front.png) · [后](../cad/comparison/native-display/vintrox-rear.png) · [左](../cad/comparison/native-display/vintrox-left.png) · [右](../cad/comparison/native-display/vintrox-right.png)
- [STEP 重导入](../cad/comparison/step-isometric.png) · [实体与颜色](../cad/comparison/step-colors.json) · [FreeCAD 原生检查](../cad/comparison/native-display/native-display-verification.json)
- [物件清单](../cad/concept-manifest.json) · [保存读回](../cad/readback-verification.json) · [展示清单](../cad/renders/render-manifest.json)

FreeCAD 26.3.0 重开后，669 个可见对象均有唯一中文名。原 667 件的漫反射 RGB 逐名保持，两件新增标字和铭牌沿用已有配色，共 74 色。低音单元和光盘插入占位继续隐藏。正式 STEP 用 `ImportGui.export` 导出可见对象，再用 `ImportGui.insert` 独立导入，按体积、质心与颜色配对 895 个实体。要在 FreeCAD 中查看彩色 STEP，使用图形界面的打开或导入功能，保留 STEP 颜色导入。只读取几何的工具可能忽略显示属性。

[展示图采用真实几何与程序化材质](../cad/comparison/studio-comparison/finishes.png)，补充漆面磨损、拉丝、握把缠带、灯光与玻璃质感。原生 CAD 保留零件颜色，照明与材质效果只出现在展示渲染。外观推测不能确定遮挡内部的形状、材料或功能，也不能作为打印、装配、光学、声学、电气和热验收。

## 独立复核

在仓库根目录运行 `python3 -B tools/verify_drone_current_delivery.py`。输出的 `passed` 表示交付文件与证据一致。`orbit_goal_met` 和 `local_goal_met` 分别报告整圈与局部目标。按[完整流程](drone-overlay-comparison.md)可重做真实 CAD 投影和读回。

只重建彩色 STEP 时，在 macOS 的独立 FreeCAD 进程运行以下命令。导出、重导入截图和逐实体核对结果写入新目录，保留当前交付。

```sh
work=$(mktemp -d)
env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" QT_QPA_PLATFORM=cocoa \
  VINTROX_FCSTD="$PWD/cad/vintrox.FCStd" \
  VINTROX_STEP_DIR="$work/export" /Applications/FreeCAD.app/Contents/MacOS/FreeCAD \
  --safe-mode --user-cfg "$work/user.cfg" --system-cfg "$work/system.cfg" \
  "$PWD/tools/export_drone_colored_step.FCMacro"
```
