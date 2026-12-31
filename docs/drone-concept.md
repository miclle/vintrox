# Drone 当前外观模型

[FreeCAD 原件](../cad/vintrox.FCStd) · [彩色 STEP](../cad/vintrox.step) · [主图](../cad/renders/hero.png) · [八方位总览](../cad/renders/orbit-board.png) · [参考对照](../cad/comparison/README.md)

模型按用户实测的 210 × 160 × 2 mm 平面屏和指定的 200 × 150 mm 可视区建立比例。四根支柱、单侧外挂筒和螺旋线缆、屏幕两侧控件与格栅都保留。当前模型用于造型与布局评审，制造分件和承力结构尚未完成。

[内部布局候选](internal-layout.md)在独立文件中试放硬件、线束、三个检修开口及局部让位。原壳有 8 个占位相交，不能把候选的净空结果套到本页原件。试改后的壳件见[合壳复测](internal-layout.md#合壳后与参考的差异)。

![整机八方位](../cad/renders/orbit-board.png)

## 造型与取舍

- 红翼侧穿孔筒相对[改模前](../cad/comparison/baseline/README.md)放大 13%，收紧尾箍并缩短端盖。筒头有四颗青色灯、中央透镜和分段灯圈。开关铭牌、六个字符、带槽拨钮和独立红标均为 CAD 实体。
- 后部大喷管沿原安装轴重建偏心卷边，12 对内外叶瓣错开半个节距，外瓣有折边、铰接头、双导轨和中央拉杆。锥盆和防尘帽向内退，保留喉管深度。三角警示符号切入实体。
- 两只小喷管从斜夹箍沿椭圆截面逐渐转向圆形喷嘴座。侧壁嵌入深色圆角夹板，带一字槽凸台。右侧实体切出让位和夹板座后，整体镜像到左侧。[保存件截面](../cad/comparison/nozzles/sections.json)只把装配后仍可见的五个圆形座面列为两种格式的验证截面，根部椭圆肩部被装配裁切，未虚构为完整可见截面。原夹箍、口沿、每侧 14 对金属叶瓣和退入 6 mm 的封片保持原位。夹板和叶瓣用于造型，未设计运动机构。[原图近景](../cad/comparison/nozzles/body.png) · [转台十帧](../cad/comparison/nozzles/turntable.png)
- 侧梁顶部各开三道槽。左侧方向键的红键降低，四枚箭头缩小。右旋钮的底座半径增至 19.5 mm，向内收进侧板。两侧格栅和背板嵌入侧板，侧板下缘延伸到屏框旁。[同相机近景对照](../cad/comparison/studio-comparison/fittings.png)
- 调整提手、翼板、天线弧线、前框内缘、肩部一字槽和背壳下角。两只扬声器连接筒切出凹座，解除与中心件及锥面的四处重叠。
- 真实面板、可视区与外层装饰罩的几何均未改变。参考显示面可能有曲率，装饰罩只模拟外观。笑脸为模型中的显示示意，无法证明真实屏幕的玻璃、发光和反射效果。

[十六轮试作](../cad/comparison/iterations/README.md)保留各轮输入、保存读回、固定视角评分、叠加图和失败原因。正式模型由[参数](../cad/comparison/iterations/sleeves/parameters.json)和 FreeCAD 宏对同一个保存基线重建。FCStd 中保留顶层中文命名的实体。要改放样和参数，使用[重建步骤](drone-overlay-comparison.md#从基线重建整套交付)。

![相同材质和灯光下的原图、改前与改后 CAD](../cad/comparison/nozzles/comparison.png)

[喷管分组测量](../cad/comparison/nozzles/README.md)保留 04、05 原图和 06 线框的边界标记。上图中每列从上到下为原图、改前 CAD 和当前 CAD。两版都从保存文件渲染，使用相同相机、材质和灯光。小喷管在 04 取机身右侧，在 05 取左侧。

## 对照结果

60 方位平均 IoU 为 **91.53738%**，87 项固定记录加权均值为 **91.42767%**，较起点高约 0.29684 个百分点，未达到 95%。七张静图均值为 87.42639%，仍把线框图和近景按固定相机计入。[逐张对照](../cad/comparison/README.md#静图逐张对照)

与上一版保存的管身参数相比，04 右侧管身可见边缘 RMS 为 9.63 px，05 左侧为 17.48 px，视频十帧的 100 个管身点合计 RMS 为 6.92 px。第 150 帧的侧夹板边界更接近参考，第 60 帧靠近外挂筒一侧的偏差仍需保留。[逐点核对](../cad/comparison/nozzles/traces.png)

与改喷管前相比，罩口和瓣端 12 组测量中有 11 组的最大偏差缩小，全部 12 组在 5% 内。整圈平均低 0.02023 个百分点，七张静图平均高 0.02271 个百分点。保留造型改善，也记录整圈回退。前罩、翼板、喷口、侧口沿和回环的 292 个原始测点各组最大偏差均在投影屏宽 5% 内。新增 42 条轨迹中 40 条达标。第 60、180 帧[后壳两处](../cad/comparison/shell-boundaries.png)仍超差。可见亮边和实体外缘并不总是重合。

## 打开模型与颜色

- [原生轴测](../cad/comparison/native-display/vintrox-isometric.png) · [前](../cad/comparison/native-display/vintrox-front.png) · [后](../cad/comparison/native-display/vintrox-rear.png) · [左](../cad/comparison/native-display/vintrox-left.png) · [右](../cad/comparison/native-display/vintrox-right.png) · [左后](../cad/comparison/native-display/vintrox-rear-left.png) · [右后](../cad/comparison/native-display/vintrox-rear-right.png)
- [STEP 重导入](../cad/comparison/step-isometric.png) · [实体与颜色](../cad/comparison/step-colors.json) · [FreeCAD 原生检查](../cad/comparison/native-display/native-display-verification.json)
- [物件清单](../cad/concept-manifest.json) · [保存读回](../cad/readback-verification.json) · [展示清单](../cad/renders/render-manifest.json)

FreeCAD 26.3.0 重开后，673 个可见对象均有唯一中文名。相对上一版 671 件可见对象，原有对象的中文名和原生颜色保持，两块新夹板沿用根部夹箍配色。低音单元和光盘插入占位继续隐藏。三只喷管共 235 个对象、275 个实体。正式 STEP 通过 `ImportGui.export` 导出，使用 `ImportGui.insert` 独立导入，按体积、质心与颜色配对 878 个实体，共 74 色。查看彩色 STEP 时需保留颜色导入选项。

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
