# Drone 固定相机与轮廓复测

[当前对照](../cad/comparison/README.md) · [改模前基线](../cad/comparison/baseline/README.md) · [各轮试作](../cad/comparison/iterations/README.md) · [原始素材与来源](../references/alexander-shevchuk-drone/README.md)

## 参考与读数边界

主指标为原视频 940 × 800 px 的 60 方位 IoU 算术平均。帧编号从 0 开始，每隔 5 帧取一次，最后一帧为 295。每帧取两幅前景掩膜的交集面积除以并集面积，先逐帧计算再求平均。95% 是整圈目标。另报三组结果，沿用历史 87 条记录的加权均值。

| 输入 | 固定相机 | 解释 |
| --- | --- | --- |
| 原视频每 5 帧 | [60 方位](../cad/comparison/dense-video-audit/cameras.json) | 绕机一周，所有方位计入 |
| 同视频每 30 帧 | [10 方位](../cad/comparison/video-comparison/cameras.json) | 32 个特征点联合透视拟合，坐标 RMS 1.95 px。这十帧也出现在整圈中 |
| 六张编号图与近景 | [7 个视角](../cad/comparison/stills-comparison/cameras.json) | 按原画幅分别投影。06 为线框，仍保留评分 |
| 接触表原图 | [10 格](../cad/comparison/sheet-comparison/cameras.json) | 按归档矩形取格，使用对应视频时刻的相机 |

十格接触表与相应视频帧的掩膜曾在相同 470 × 400 px 下测得平均 IoU 96.71%。同一份历史渲染对两种来源分别为 90.92% 和 89.33%。静态图 05 的一次相机试拟合用 18 个点调整、12 个点留出，留出点的重投影误差中位数从 13.99 px 降到 0.99 px。两项研究可在提交 `6ebe78b` 查阅。当前复测不替换相机，也不按试作逐轮重新拟合。

## 几何与计分

1. 从保存的 FCStd 读回可见零件和原生颜色，以 0.12 mm 线性偏差三角化。Blender 从相机的视点、目标、焦距、传感器宽度、滚转角及画幅投影。禁止拉伸、非刚性变形和逐件图像对齐。
2. 原评分用 Cycles CPU 16 采样，CAD 前景取 `alpha > 127`。只移除支柱轴、套座、脚垫各四个与中央座一个，共 13 个对象。剩下的 660 件一起渲染，遮挡由三维几何产生。未遮掉支柱周围的画面。带四支柱的展示图和原生检查包含全部 673 件。
3. 参考前景取 `max(RGB)>10`，作一像素闭运算并填充小于 100 像素的孔。该规则在起点已经生效。更早的[阈值 18 记录](../cad/comparison/conservative-th18-2026-12-28/README.md)针对改模前几何，当时发现干净黑背景角落的最高通道值为 4，阈值 18 会漏掉深色零件。阈值差异不计入本次几何收益。
4. 输出原参考、CAD、各占 50% 的叠加、边缘与轮廓差异。差异图中，灰色代表重合，青色仅在参考中出现，红色仅在 CAD 中出现。[独立统计](../cad/comparison/orbit-diagnostics.json)复算每帧前景、并集和独有像素。落在被前景包围的暗区的 CAD 像素可能对应阴影、黑色材料或真开口，全部参与原评分。

单独的[材质对照](../cad/comparison/studio-comparison/comparison-board.png)与视频十方位共用相机和网格。它使用 Metal 40 采样，改变表面着色与照明。抗锯齿等差异使二值掩膜每帧有 67 至 126 个像素变化，[逐帧记录](../cad/comparison/shell-boundaries.json)与正式成绩分开。带支柱的主图为 2048 × 2048 px、96 采样，八方位总览为 2400 × 1200 px，每 45° 一张，共用正交比例。

## 局部 5% 如何判断

将实测 210 × 160 × 2 mm 平面屏的八个角点投影，取画面水平方向最大、最小横坐标之差。容差是该跨度的 5%，不使用整幅图片宽度或 200 mm 可视区代替。侧视时容差可小到约 4.4 px。用不透明零件 ID 图定位可见边界，保留被遮挡的原测点。

- [前罩、翼板和大喷口](../cad/comparison/landmarks/components.json)沿用 140 个原图点和零件名。[回环](../cad/comparison/landmarks/loops.json)保留 96 点，[侧圆环](../cad/comparison/side-ring-fit.json)保留 56 点。对每个原点计算最近可见边缘的欧氏距离。该组最大距离除以投影屏宽不超过 0.05 才算通过。
- [喷管局部](../cad/comparison/nozzles/README.md)使用改模前固定的 158 个原图标记。04、05、06 沿用各自的静图相机，将分辨率还原到 1920 × 1646。每张图分别检查大喷管和近侧小喷管的罩口、瓣端，共 12 组。整幅渲染后按零件 ID 分组提取边缘，再在固定窗口量到可见边缘的最近距离。这些测点参与过造型调整，不能作为盲测，也不加入整圈评分。
- [管身测量](../cad/comparison/nozzles/housing.json)另取 04、05 两处 420 px 近景和十帧 210 px 视频窗口，量到喷管外罩自身可见边界的最近距离，包含侧夹板形成的遮挡边。保留 44 个静图点与 100 个视频点的原始坐标。两种分辨率分开统计，均不加入原有 5% 判据。
- [新增轨迹](../cad/comparison/landmarks/details.json)来自八个视频方位的 436 个手工标记，覆盖外挂筒、两侧按键与格栅、提手、线缆、机壳、灯和喷口等。逐段按不超过 1 px 的间距插值。42 条轨迹均从参考量到 CAD，11 条闭合轨迹还从 CAD 外缘逐像素量回参考，取双向较大值。仅在这些局部外缘提取时填充组内孔洞。开放轨迹只覆盖可见段。
- 第 90、240 帧的九条新增轨迹单列用于交叉检查，均在 5% 内。这两个方位在原评分中存在。不能据此声称做了独立盲测或全表面都合格。
- 第 60、180 帧的[亮边诊断](../cad/comparison/shell-boundaries.png)标出参考线、CAD 可见边界和最大偏差连线。参考线落在两侧后护板投影内部。光照、材质和分件边界的贡献尚无法唯一确定。保留原误差，不以移动标注、忽略遮挡或挖空实体降低读数。

### 两处背壳的实体复核

从两处最大误差像素的中心向 660 个可见非支撑零件的精确实体发射视线，沿水平方向逐像素检查到 5% 容差向上取整的位置。每处检查 19 条视线。第 60 帧的 19 条视线均先碰到左后护板同一曲面。第 180 帧，水平偏移 −9 至 +5 px 的 15 条视线先碰到右后护板同一曲面，+6 至 +8 px 先碰到后框，+9 px 先碰到接口承接面。[逐条交点与法向](../cad/comparison/shell-rays.json)只说明此 CAD 的可见表面。对参考实物是否有缝、反射来自何种材料，不作推断。

```sh
fc=/Applications/FreeCAD.app/Contents/Resources
PYTHONPATH="$fc/lib" "$fc/bin/python" tools/probe_drone_shell.py
```

## 逐像素复算与两轮对照

[无损二值图](../cad/comparison/orbit-masks.zip)保存一份视频参考和 17 组真实 CAD 的 60 个方位。每幅图为 940 × 800 px 的 PBM P4，黑色位为前景。路径为 `reference/160.pbm`、`baseline/160.pbm`、`flush/160.pbm`、`nozzles/160.pbm`、`cowls/160.pbm`、`sleeves/160.pbm` 等，文件名按视频帧号补足三位。`sources.json` 记录原视频、相机、各次 FCStd、网格及渲染清单的哈希。二值图只保留原分辨率的前景信息，彩色画面和标注另见[各轮对照](../cad/comparison/iterations/README.md)。

`python3 -B tools/verify_drone_current_delivery.py` 使用标准库逐图核对归档、输入和每行末尾的填充位，按位取交集、并集，重算 17 × 60 个 IoU。要查看某帧，在仓库根目录运行以下命令。将 `baseline`、`sleeves` 换成任意两轮的目录名，将帧号改为 0 至 295 内的 5 的倍数即可。

```sh
dest=$(mktemp -d)
py=/Applications/FreeCAD.app/Contents/Resources/bin/python
"$py" -B tools/archive_drone_masks.py draw baseline sleeves 150 "$dest/lowest.png"
"$py" -B tools/archive_drone_masks.py draw baseline sleeves 255 "$dest/regression.png"
```

前两列与原评分的差异配色一致。第三列绿色表示从失配变为匹配，粉色表示从匹配变为失配，暗灰标出参考前景。两种变化都以整幅二值图为准。改变的像素数和 IoU 的变化不能直接换算，因为逐帧并集面积也会变化。

要对照一次新的渲染，先按下节生成 `$work/review`，再执行以下命令。工具重新解码视频、运行原来的分割函数，并从 60 张 CAD 原图的 alpha 通道提取二值图，与归档逐像素比对。重放其他试作时选择匹配的目录名。不同软件版本的抗锯齿可能造成像素差异。

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/python -B tools/archive_drone_masks.py check sleeves "$work/review"
```

`pack` 用于原始渲染刚完成、所有试作的生成目录仍在时。它要求输入目录下的 `baseline/` 和各试作名目录直接包含对应的 `meshes.json`、`dense-renders/` 及 `dense-comparison/`，并核对原始 FCStd 和网格哈希。命令为 `"$py" -B tools/archive_drone_masks.py pack "$reviews" "$dest/orbit-masks.zip"`。追加试作时可加 `--previous 旧归档.zip`。工具重新解码参考，复核旧归档各模型的来源、网格和全部 IoU，只需提供新增轮次的原始渲染目录。独立重建会产生新的文件哈希，应使用 `check` 复核像素，保留原始归档。

## 从保存模型重建与复测

先在仓库根目录使用 Python 3.11 或更高版本检查现有记录。以下两条只需要标准库，第二条在临时副本上测试内容缺失和错误数据。

```sh
python3 -B tools/verify_drone_current_delivery.py
python3 -B -m unittest discover -s tests -p test_drone_delivery.py -v
```

要重新渲染，已验证的环境为 macOS、FreeCAD 26.3.0 自带 Python 与 OCCT 8.0.2、NumPy、Pillow、SciPy、Blender 5.1.1 Cycles 和 PATH 中的 ffmpeg。默认从 `/Applications` 查找程序，支持 `FREECAD_BIN`、`FREECAD_RESOURCES` 和 `BLENDER_BIN` 覆盖。GUI 使用隔离配置。以下命令在新目录输出四组原尺寸图像、叠加与差异图、ID 图和全部局部测量。

```sh
work=$(mktemp -d)
tools/review_drone_model.sh cad/vintrox.FCStd "$work/review"
tools/review_drone_nozzles.sh cad/vintrox.FCStd "$work/closeup" "$work/review/meshes.json"
tools/check_drone_display.sh cad/vintrox.FCStd "$work/review/meshes.json" "$work/capture"
tools/render_drone_previews.sh cad/vintrox.FCStd "$work/review" "$work/finished"
/Applications/FreeCAD.app/Contents/Resources/bin/python tools/explain_drone_differences.py \
  cad/vintrox.FCStd "$work/review" "$work/finished"
```

无 Metal 设备时，可为展示脚本设置 `DRONE_DEVICE=CPU`。正式评分固定为 CPU。查看整圈第 160 帧可打开 `$work/review/dense-comparison/orbit-160-comparison.png`。十个重合视角沿用 `video-00` 至 `video-09` 名称。脚本使用空输出目录，避免旧文件混入。

## 材质与布光

[原尺寸局部对照](../cad/comparison/studio-comparison/finishes.png)依次显示视频、调整前和选定的表面效果。[十方位数据](../cad/comparison/studio-comparison/finishes.json)按每个完整的 940 × 800 画幅计算。将 CAD 的透明背景按原始 alpha 合成到黑底，与视频 RGB8 每通道作绝对差，再对所有通道、像素和十帧等权平均。黑色背景、暗部、轮廓错位和视频压缩都影响这个值。没有调节相机、修改原图或按视角单独设灯。在相同参考上选材和报告读数，不能用来证明实物色准、几何精度或未知材质。

[布光试验](../cad/comparison/studio-comparison/light-studies.png)保留 `hubs` 试作上的原展示设置和九次试调。[数据](../cad/comparison/studio-comparison/light-studies.json)只在共同的第 0、60、90、120、150、180 帧上横向比较全部试调。低位补光会让喷口过亮，过强的侧灯使黄翼发白。当时选定的共享灯光用于 `flush`。喷嘴改版时细分卷边、金属片和拉杆的材质，并增加喷口下方及两侧的条形补光。[喷管改前与改后](../cad/comparison/nozzles/comparison.png)均用这套展示设置重新渲染，方便单看几何与遮挡的变化。屏幕斜纹、涂层、织带和金属反射仅在展示渲染中出现。之后的正式重渲与试调可能有量化差异。

使用前述“从保存模型重建与复测”产生的 `$work/review` 与 `$work/finished`，在同一网格上重放调整前的材质。旧着色脚本仅从 Git 临时提取，不替换工作区文件。

```sh
mkdir "$work/previous"
git show 212e679:tools/drone_materials.py > "$work/previous/drone_materials.py"
cp tools/render_drone_concept.py "$work/previous/"
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python "$work/previous/render_drone_concept.py" -- \
  --studio --model cad/vintrox.FCStd --meshes "$work/review/meshes.json" \
  --comparison cad/comparison/video-comparison/cameras.json --device METAL \
  --output "$work/previous/renders"
/Applications/FreeCAD.app/Contents/Resources/bin/python tools/compare_drone_finishes.py \
  "$work/previous/renders" "$work/finished/studio-renders" "$work/colour-study"
```

## 近景

[近景图](../cad/comparison/studio-comparison/fittings.png)按列显示原参考与四轮 CAD，记录的是喷管改版之前的侧控与格栅试作，最后一列为 `flush`。每轮先用同样的材质和固定相机渲染七张静图，再按[配置中的八个矩形](../cad/comparison/studio-comparison/fittings.json)截取 248 × 161 px 的局部。参考只按标定画幅等比缩放，保持与渲染一致的取景。各列未单独移动、缩放、调亮或锐化。

开关铭牌的遮挡用完整画幅的零件 ID 图复核。只对 alpha 大于 127、距最近 ID 色的 RGB8 欧氏距离小于 6 的像素计数。抗锯齿像素的归属可能受零件排列影响。早期试作用各自的原始顺序，重建后的计数可能略有变化。这些像素数不参与轮廓评分。

在仓库根目录运行下列命令。使用空目录临时提取当时的脚本、相机与标注。最后一轮的 ID 排列以当时保存的 `flush` 为准。

```sh
set -eu
work=$(mktemp -d)
py=/Applications/FreeCAD.app/Contents/Resources/bin/python
bl=/Applications/Blender.app/Contents/MacOS/Blender
git show 4e9bba4:cad/vintrox.FCStd > "$work/base.FCStd"
mkdir "$work/historical"
git archive 7d08cdd tools cad/comparison cad/vintrox.FCStd | tar -xf - -C "$work/historical"
ln -s "$PWD/references" "$work/historical/references"
(
cd "$work/historical"
for name in hubs tactile keys flush; do
  t="$work/$name"
  tools/build_drone_candidate.sh "$work/base.FCStd" "cad/comparison/iterations/$name/parameters.json" "$t"
  cp "$t/model/candidate.FCStd" "$t/vintrox.FCStd"
  if [ "$name" = flush ]; then
    tools/review_drone_model.sh "$t/vintrox.FCStd" "$t/review" cad/vintrox.FCStd
  else
    tools/review_drone_model.sh "$t/vintrox.FCStd" "$t/review"
  fi
  "$bl" --background --factory-startup --python-exit-code 1 \
    --python tools/render_drone_concept.py -- --studio --model "$t/vintrox.FCStd" \
    --meshes "$t/review/meshes.json" --comparison cad/comparison/stills-comparison/cameras.json \
    --output "$t/detail-studio" --device METAL
done
"$py" tools/compare_drone_fittings.py "$work/hubs" "$work/tactile" "$work/keys" "$work/flush" "$work/fittings"
)
```

## 从基线重建整套交付

须能读取造型基线 `4e9bba4` 与喷管改版前的 `7d08cdd`。精确复现已交付模型时，给 `review_drone_model.sh` 提供第三个参数 `cad/vintrox.FCStd`。它只提供可见名称的排列，要求集合与数量完全一致。三角面、顶点、材质和颜色来自重新生成的模型。比较不同零件集合的候选时省略第三个参数，按各自保存顺序渲染。

FreeCAD 每次保存时，`GuiDocument.xml` 中的显示项顺序可能改变。按序分配的零件 ID 颜色随之变化。首次空目录重建时，整圈评分和各组最大值都相同，但侧口沿一个等距最近点坐标变化，右侧穿孔法兰一处辅助距离由 18.4391 变为 19.0000 px。保留原计分和原像点，用固定名称顺序消除这种不确定性。

下列命令从原件重新生成参数化候选、独立导入彩色 STEP、检查接合与实体，再收集展示和评分记录。执行时使用新目录，保留正式文件。

```sh
set -eu
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
py="$fc/bin/python"
git show 4e9bba4:cad/vintrox.FCStd > "$work/base.FCStd"
git show 7d08cdd:cad/vintrox.FCStd > "$work/old.FCStd"
recipe=cad/comparison/iterations/sleeves/parameters.json
t="$work/trial"
tools/build_drone_candidate.sh "$work/base.FCStd" "$recipe" "$t"
cp "$t/model/candidate.FCStd" "$t/vintrox.FCStd"
tools/review_drone_model.sh "$t/vintrox.FCStd" "$t/review" cad/vintrox.FCStd
tools/check_drone_display.sh "$t/vintrox.FCStd" "$t/review/meshes.json" "$t/capture"
tools/render_drone_previews.sh "$t/vintrox.FCStd" "$t/review" "$t/finished"
"$py" tools/explain_drone_differences.py "$t/vintrox.FCStd" "$t/review" "$t/finished"
tools/review_drone_nozzles.sh "$t/vintrox.FCStd" "$t/closeup" "$t/review/meshes.json"
PYTHONPATH="$fc/lib" "$py" tools/export_candidate_drone_meshes.py \
  --model "$work/old.FCStd" --output "$work/old-mesh.json"
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/render_drone_concept.py -- \
  --studio --model "$work/old.FCStd" --meshes "$work/old-mesh.json" \
  --comparison "$t/closeup/cameras.json" --device METAL --output "$t/previous-nozzles"
mkdir "$work/sleeves"
cp "$recipe" "$work/sleeves/parameters.json"
"$py" tools/archive_drone_iteration.py "$t" "$work/sleeves"
PYTHONPATH="$fc/lib" "$py" tools/collect_drone_delivery.py "$t" "$work/sleeves" "$work/out" > "$work/summary.json"
"$py" tools/archive_drone_masks.py check sleeves "$t/review"
"$py" tools/verify_drone_replay.py "$work" > "$work/replay.json"
cat "$work/replay.json"
```

`$work/out` 包含本轮 FCStd、彩色 STEP、交付清单及清单登记的 44 份检查、图像和渲染文件，供独立复核。另将评分摘要和同机重建对比分别写入 `$work/summary.json` 和 `$work/replay.json`。固定相机、历史标注、基线和试作归档另存于 `cad/comparison/`。收集脚本不覆盖仓库。FCStd 和 STEP 含保存元数据，哈希用于约束同一次生成的文件。跨次重建需对比可见对象、几何、颜色、接合、逐帧读数和局部测量，不能以哈希变化推断外形变化。

[同机重建记录](../cad/comparison/replay.json)来自独立保存和导出。验证器先分别检查两套文件的哈希关联，再对照全部三角网格、零件顺序、材质、RGB 和 15 份报告的非哈希字段。网格只归一化文件首部的源模型哈希。原生截图、STEP 重导入截图和 Metal 预览按实际 RGB 统计差异。相同环境下这次测得的差异见[验证记录](validation.md#cad-验证工具与回归)，跨平台图像仍可能不同。
