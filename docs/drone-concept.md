# Drone 当前外观模型

[FreeCAD 原件](../cad/vintrox.FCStd) · [彩色 STEP](../cad/vintrox.step) · [主图](../cad/renders/hero.png) · [八方位总览](../cad/renders/orbit-board.png) · [参考对照](../cad/comparison/README.md)

模型按用户实测的 210 × 160 × 2 mm 平面屏和指定的 200 × 150 mm 可视区建立比例。四根支柱、单侧外挂筒和螺旋线缆、屏幕两侧控件与格栅都保留。当前模型用于造型与布局评审，制造分件和承力结构尚未完成。

[内部布局候选](internal-layout.md)在独立文件中试放硬件、线束、三个检修开口及局部让位。原壳有 8 个占位相交，不能把候选的净空结果套到本页原件。试改后的壳件见[合壳复测](internal-layout.md#合壳后与参考的差异)。

![整机八方位](../cad/renders/orbit-board.png)

## 造型与取舍

- 红翼侧穿孔筒相对[改模前](../cad/comparison/baseline/README.md)放大 13%，收紧尾箍并缩短端盖。筒头有四颗青色灯、中央透镜和分段灯圈。开关铭牌、六个字符、带槽拨钮和独立红标均为 CAD 实体。
- 重新放样两侧小喷口，每个保留 14 片收口叶片。后部大喷口采用偏心椭圆卷边，保留通孔和 12 片叶片。三角警示符号切入实体。喷口下方仍为两根独立回环。
- 侧梁顶部各开三道槽。左侧方向键的红键降低，四枚箭头缩小。右旋钮的底座半径增至 19.5 mm，向内收进侧板。两侧格栅和背板嵌入侧板，侧板下缘延伸到屏框旁。[同相机近景对照](../cad/comparison/studio-comparison/fittings.png)
- 调整提手、翼板、天线弧线、前框内缘、肩部一字槽和背壳下角。两只扬声器连接筒切出凹座，解除与中心件及锥面的四处重叠。
- 真实面板、可视区与外层装饰罩的几何均未改变。参考显示面可能有曲率，装饰罩只模拟外观。笑脸为模型中的显示示意，无法证明真实屏幕的玻璃、发光和反射效果。

[十三轮试作](../cad/comparison/iterations/README.md)保留各轮输入、保存读回、固定视角评分、叠加图和失败原因。正式模型由[参数](../cad/comparison/iterations/flush/parameters.json)和 FreeCAD 宏对同一个保存基线重建。FCStd 中保留顶层中文命名的实体。要改放样和参数，使用[重建步骤](drone-overlay-comparison.md#从基线重建整套交付)。

## 对照结果

60 方位平均 IoU 为 **91.53612%**，较起点高 0.29558 个百分点，未达到 95%。七张静图均值回退约 0.064 个百分点，其中线框图回退 0.559 个百分点，近景改善 0.287 个百分点。[逐张对照](../cad/comparison/README.md#静图逐张对照)

选用当前造型是因为外挂筒、侧控、回环和小喷口等多方向局部偏差同时缩小，指定的原有接触均保持。前罩、翼板、喷口、侧口沿和回环的 292 个原始测点各组最大偏差均在投影屏宽 5% 内。新增 42 条轨迹中 40 条达标。第 60、180 帧[后壳两处](../cad/comparison/shell-boundaries.png)仍超差。可见亮边和实体外缘并不总是重合。

## 打开模型与颜色

- [原生轴测](../cad/comparison/native-display/vintrox-isometric.png) · [前](../cad/comparison/native-display/vintrox-front.png) · [后](../cad/comparison/native-display/vintrox-rear.png) · [左](../cad/comparison/native-display/vintrox-left.png) · [右](../cad/comparison/native-display/vintrox-right.png)
- [STEP 重导入](../cad/comparison/step-isometric.png) · [实体与颜色](../cad/comparison/step-colors.json) · [FreeCAD 原生检查](../cad/comparison/native-display/native-display-verification.json)
- [物件清单](../cad/concept-manifest.json) · [保存读回](../cad/readback-verification.json) · [展示清单](../cad/renders/render-manifest.json)

FreeCAD 26.3.0 重开后，671 个可见对象均有唯一中文名。原 667 件的漫反射 RGB 逐名保持，新增的铭牌、标字、第四颗灯和拨钮红标均沿用已有配色，共 74 色。低音单元和光盘插入占位继续隐藏。正式 STEP 用 `ImportGui.export` 导出可见对象，再用 `ImportGui.insert` 独立导入，按体积、质心与颜色配对 897 个实体。要在 FreeCAD 中查看彩色 STEP，使用图形界面的打开或导入功能，保留 STEP 颜色导入。只读取几何的工具可能忽略显示属性。

[展示图采用真实几何与程序化材质](../cad/comparison/studio-comparison/finishes.png)，补充漆面磨损、拉丝、握把缠带、灯光与玻璃质感。原生 CAD 保留零件颜色，照明与材质效果只出现在展示渲染。侧板和前罩等处的重叠仍需在制造分件时处理，详见[已知接合情况](enclosure.md#当前外观与参考差异)。外观推测不能确定遮挡内部的形状、材料或功能，也不能作为打印、装配、光学、声学、电气和热验收。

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
