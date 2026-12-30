# 底部两根小喷管与三处喷嘴对照

[04、05 原图与 06 线框来源](../../../references/alexander-shevchuk-drone/README.md) · [管身对照](body.png) · [转台十帧](turntable.png) · [标记与读数](housing.json) · [正式外观](../../vintrox.FCStd)

## 小喷管管身

从左到右分别为参考、上一版 `cowls` 和本轮 `sleeves`。04 为右侧，05、06 为左侧。上轮已经调整了金属喷嘴，本轮只替换两只管身并增加两块深色侧夹板。口沿、封片、双层叶瓣、根部夹箍和回环都没移动。669 个保留对象的网格和原生颜色与上轮逐件相同。

![原图、上轮与本轮管身](body.png)

上轮管身中段向外鼓起，斜看像被压扁。新管身从原夹箍沿逐渐转向的圆截面放样到喷嘴圆座，侧壁让出夹板位置。参考 04、06 与转台第 150 帧可见的带槽凸台用实体表现。右侧先切出安装让位，再绕机身中面镜像到左侧。保存重开后，两边 74 对实体做双向差集，没有剩余实体。[两块侧夹板与管身](../../readback-verification.json)各有约 257 mm² 接合面。这些尺寸仅描述造型，夹板没有可动或承力设计。

[保存文件截面检查](sections.json)从两种文件中分别取出两只管身。使用根部夹箍和喷嘴座的方向，在放样的七个位置切过外壁，每段圆弧各取 361 点。FCStd 和 STEP 各 14 个截面，采样半径相对设计值的最大绝对偏差均约 0.00013 mm。主壳让位和夹板座切掉了靠近根部的部分外壁，最短一处保留了整圆约 69% 的弧长。该结果仅适用于所取截面的剩余圆弧，不约束截面间的曲面或实物打印精度。

| 原图可见管身 | 上轮 RMS | 本轮 RMS | 上轮最大距离 | 本轮最大距离 |
| --- | ---: | ---: | ---: | ---: |
| 04 右侧，23 点 | 19.42 px | 9.30 px | 45.19 px | 19.42 px |
| 05 左侧，21 点 | 12.23 px | 19.32 px | 36.24 px | 37.59 px |

[转台原像素裁切](turntable.png)每隔 30 帧取一张，在每张可见的管身肩部、侧壁或夹板交界处取 10 点。第 150 帧 RMS 从 9.42 降至 3.67 px，第 60 帧从 2.98 增至 7.64 px。十帧中四帧降低、六帧升高。两轮 100 点的距离平方和恰好均为 5,511 px²，总 RMS 均为 7.42 px。选定本轮主要考虑圆形过渡和夹板轮廓。05 和视频第 60 帧靠近外挂筒的肩部仍有差距。

[逐帧标记图](traces.png)中黄色为原图点，青色为 CAD 最近可见边界，红线为偏差。静图窗口 420 × 420 px，视频窗口 210 × 210 px。同一行使用同一窗口和相机，未单独对齐、镜像或变形。边界取不透明零件 ID 图中的近侧管身，包含因夹板、外挂筒等遮挡产生的边缘。手工标注是在查看候选后补充的，无法唯一确定暗处轮廓。两种分辨率分开统计，未纳入原 5% 测量或 87 项整机评分。

相对上轮，整圈 60 帧修正 7,182 个前景判定，新增 9,091 个偏差。改善最大的是[第 215 帧](orbit-215-changes.png)，整机 IoU 从 93.59018% 升至 93.71440%。回退最大的是[第 40 帧](orbit-040-changes.png)，从 91.58853% 降至 91.46219%。绿色为修正，粉色为新增偏差。

## 三处喷嘴

[固定相机](../stills-comparison/cameras.json) · [158 个原图标记](../landmarks/nozzles.json) · [同灯光几何对照](comparison.png) · [整机评分方法](../../../docs/drone-overlay-comparison.md)

| 保存模型 | 后部大喷口 | 左右小喷口 | 像素与投影屏宽 |
| --- | --- | --- | --- |
| 改前，提交 `7d08cdd` | [大喷口](before/rear.png) | [两个小喷口](before/lower.png) | [测量](before/measurements.json) |
| 本轮 `sleeves` | [大喷口](after/rear.png) | [两个小喷口](after/lower.png) | [测量](after/measurements.json) |

每张图按 04、05、06 排行。04 中靠近相机的是机身右侧小喷口，05、06 是左侧。每行依次为原图、保存模型的展示渲染、各占一半的叠加和边界诊断。原图在黑底上，CAD 按真实 alpha 合成到黑底。最后一列为方便辨认线条，将参考亮度降至 65%，原图和叠加不作此处理。黄色为手工标记，青色为 CAD 可见边界，红线连向最近的同组边界。06 的线框仅供几何交叉检查。

沿用七张静图中的原相机，只将画幅从 960 × 823 恢复至 1920 × 1646。网格读自保存的 FCStd。与整机流程相同，13 个支撑对象留在原件中，对照时排除，喷嘴改版前有 658 件、本轮有 660 件一起投影。根据完整画面的不透明 ID 图先取边缘，然后在固定窗口里读数。对照两侧喷口时没有镜像、缩放或移动单张图。图中明暗还受材质、遮挡和布光影响。

每个窗口分别检查罩口分界和金属片末端。报告中的坐标以窗口左上角为原点，`box` 为原图中的左、上、右、下像素位置。按原点到同组可见边缘的最近距离计算 RMS、最大值和最大值除以实测平面屏八角投影横向跨度。反光、线框重叠和遮挡会带来标注误差，最近点也可能落在邻片或遮挡边。这些是用于改模的可见段单向诊断，不替换原 87 个视角的整机评分或原始部件测点，也不能据此确定隐藏形状与实物尺寸。

## 转台复查

从补充的 42 条轨迹中单列[九条喷管轨迹](../visible-details.json)。改前、当前均用原相机，最大偏差均在 5% 内。第 60、180 帧的大喷管偏差增大，四条小喷管轨迹改善。表中空格表示该帧未为相应部件设轨迹。

| 视频帧 | 大喷管，改前 → 当前 | 近侧小喷管，改前 → 当前 |
| --- | ---: | ---: |
| 0 |  | 3.86% → 3.86% |
| 60 | 3.94% → 4.46% | 3.97% → 3.55% |
| 90 | 2.42% → 2.42% | 2.25% → 1.57% |
| 120 | 4.03% → 3.92% |  |
| 180 | 3.70% → 4.57% | 4.50% → 4.38% |
| 240 |  | 4.39% → 3.65% |

历史对照 `flush → cowls` 的 60 帧合计修正 54,014 个前景判定，另增 54,763 个偏差。改善最大的是[第 65 帧](orbit-065-changes.png)，整机 IoU 从 91.20326% 升至 91.35367%。回退最大的是[第 105 帧](orbit-105-changes.png)，从 90.94585% 降至 90.71015%。两图将原参考的黑色和阴影按原规则计入，绿色是改善，粉色是新增偏差。可用[逐像素比较](../../../docs/drone-overlay-comparison.md#逐像素复算与两轮对照)命令，将两轮设为 `flush cowls` 复核。

## 未采用的几何

[筛选记录](screening.json)保留每组原始最近点、距离统计、模型与网格摘要。前四项只做局部试模，不计入整圈试作次数。第五项完成了整圈评分，但遮住了底部回环的一个测点。

| 试作 | 罩口与瓣端 ≤ 5% | 最大偏差 | 未采用的原因 |
| --- | ---: | ---: | --- |
| `arc` | 8/12 | 5.74% | 内喉与后框、凹槽内衬分别交叠 13.11、7.68 mm³，05 和 06 的大喷管均超差 |
| `flute` | 9/12 | 5.60% | 05 大喷管瓣端和 06 大喷管两组均超差 |
| `spline` | 10/12 | 5.34% | 06 大喷管罩口和瓣端仍超差 |
| `camber` | 11/12 | 5.04% | 06 大喷管瓣端仍超差 |
| [`nozzles`](../iterations/nozzles/audit.json) | 12/12 | 4.72% | 视频第 60 帧左回环原标记 (651, 693) 到最近可见边缘 9 px，占投影屏宽 5.05% |

## 复现

在仓库根目录使用 [FreeCAD 与 Blender 环境](../../../docs/drone-overlay-comparison.md#从保存模型重建与复测)。以下命令读回改前文件并生成独立结果。当渲染工具或材质发生变化时，用记录所列提交的对应文件复现当时的效果。Metal 采样可能出现少量像素差异。

```sh
work=$(mktemp -d)
git show 7d08cdd:cad/vintrox.FCStd > "$work/before.FCStd"
tools/review_drone_nozzles.sh "$work/before.FCStd" "$work/before"
tools/review_drone_nozzles.sh cad/vintrox.FCStd "$work/current"
```

每次使用不存在的输出目录，结果在其 `boards/` 中。如果已有完整复测目录，可将其中的 `meshes.json` 作为第三个参数复用。工具核对源模型、相机、图片、网格与可见对象。无 Metal 时可设 `DRONE_DEVICE=CPU`。

### 核对两份保存文件的管身截面

```sh
fc=/Applications/FreeCAD.app/Contents/Resources
run=$(mktemp -d)
PYTHONPATH="$fc/lib" "$fc/bin/python" -B tools/probe_lower_pods.py "$run/sections.json"
```

脚本先按质心匹配 STEP 实体，取每个管身面积最大的外壁面，按[放样参数](../iterations/sleeves/parameters.json)生成切面。截面检查要求对应弧段数一致、弧长差低于 0.00001 mm，且每个采样半径离目标不超过 0.001 mm。靠近喷嘴座的四个截面还要求保留至少 99.9% 的周长。这些限值只用于检查数值几何。

### 复算上一轮与本轮管身

在仓库根目录读取两次保存的正式模型，用相同的渲染器、展示材质和原相机重做近景与十帧转台。下面的命令使用上文列出的 FreeCAD 和 Blender 环境。

```sh
set -eu
work=$(mktemp -d)
py=/Applications/FreeCAD.app/Contents/Resources/bin/python
bl=/Applications/Blender.app/Contents/MacOS/Blender
mkdir "$work/cowls" "$work/sleeves"
git show d8a8f66:cad/vintrox.FCStd > "$work/cowls/vintrox.FCStd"
cp cad/vintrox.FCStd "$work/sleeves/vintrox.FCStd"
for model in cowls sleeves; do
  dir="$work/$model"
  mkdir -p "$dir/review" "$dir/finished"
  tools/review_drone_nozzles.sh "$dir/vintrox.FCStd" "$dir/closeup"
  "$bl" --background --factory-startup --python-exit-code 1 \
    --python tools/render_drone_object_ids.py -- --model "$dir/vintrox.FCStd" \
    --meshes "$dir/closeup/meshes.json" --cameras cad/comparison/video-comparison/cameras.json \
    --output "$dir/review/video-ids"
  "$bl" --background --factory-startup --python-exit-code 1 \
    --python tools/render_drone_concept.py -- --model "$dir/vintrox.FCStd" \
    --meshes "$dir/closeup/meshes.json" --studio --device "${DRONE_DEVICE:-METAL}" \
    --comparison cad/comparison/video-comparison/cameras.json --output "$dir/finished/studio-renders"
done
"$py" -B tools/compare_lower_pods.py "$work/cowls" "$work/sleeves" "$work/boards"
```

若保留了两轮[完整重建](../../../docs/drone-overlay-comparison.md#从基线重建整套交付)的工作目录，也可直接给末行命令传入两个 `trial` 目录和一个新输出目录。程序校验相机、模型、零件数量、材质与渲染输入，输出三张图板及 `housing.json`。
