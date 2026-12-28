# 外观试作与取舍

每轮从同一个[保存基线](../baseline/README.md)开始。每个子目录保存输入参数、真实 CAD 叠加图和读回记录。`audit.json` 含模型与网格哈希、逐帧 IoU 和各轨迹的最大偏差。图板依次是视频第 0、30、60、90、120、150、160、180、210、270 帧，含原参考、渲染、50% 叠加及差异。固定 60 方位完整数据保留在 `orbit`，所有组的相机哈希与平均分在 `fixed_camera_groups`。

| 试作 | 整圈平均 IoU | 补充轨迹 ≤ 5% | 结论 |
| --- | ---: | ---: | --- |
| [起点](../baseline/orbit-diagnostics.json) | 91.24054% | 26/42 | 原实测屏和四支柱保持 |
| [外挂筒、侧控、翼板](fittings/comparison.png) | 91.31613% | 30/42 | [未采用](fittings/audit.json)，黄翼超差，接合松开 |

第一轮将外挂筒等比加大 10%，左侧按键盘半径从 16 增至 18.8 mm，右侧旋钮底座半径从 18 增至 19.5 mm，减小突出量。两侧翼板各自绕安装座转动，翼板附属件随动。第 210 帧黄翼取点 (715,155) 达到 5.024%。筒内衬和线缆护套分离 0.597 mm，左翼骨架和音箱颈部分离 1.118 mm。两处中文名保存时正确，FreeCAD 26.3.0 重新打开后出现问号。后续保存把 XML 非 ASCII 字符写作等价字符引用，核对解析结果，逐件比对重开后的名称。首轮原始失败记录仍保留。

## 重建与复测

在仓库根目录运行。工具依赖见[复现说明](../../../docs/drone-overlay-comparison.md)。使用本机独立 FreeCAD GUI 进程和空目录，不操作当前打开的设计。示例中首轮预期在接触读回处返回非零，仍可在检查读回 JSON 后执行复测。重放时中文名已受保护。原始归档不会被覆盖。

```sh
work=$(mktemp -d)
git show 4e9bba4:cad/vintrox.FCStd > "$work/base.FCStd"
recipe=cad/comparison/iterations/fittings/parameters.json
tools/build_drone_candidate.sh "$work/base.FCStd" "$recipe" "$work/trial"
tools/review_drone_model.sh "$work/trial/model/candidate.FCStd" "$work/trial/review"
mkdir "$work/evidence"
cp "$recipe" "$work/evidence/parameters.json"
/Applications/FreeCAD.app/Contents/Resources/bin/python tools/archive_drone_iteration.py "$work/trial" "$work/evidence"
```

FCStd、STEP 内含保存时间和文档元数据。哈希用来关联同一次运行，重建后还需比较实体、可见对象、颜色、接合、投影和逐帧结果。已有接触检查核对涉及改动件的原接触对，不能排除新增干涉或证明配合、壁厚、强度与可打印性。未采用的试作不复制整套大文件。
