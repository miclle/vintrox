# 外观试作与取舍

每轮从同一个[保存基线](../baseline/README.md)开始。每个子目录保存输入参数、真实 CAD 叠加图和读回记录。`audit.json` 含模型与网格哈希、逐帧 IoU 和各轨迹的最大偏差。图板依次是视频第 0、30、60、90、120、150、160、180、210、270 帧，含原参考、渲染、50% 叠加及差异。固定 60 方位完整数据保留在 `orbit`，所有组的相机哈希与平均分在 `fixed_camera_groups`。

| 试作 | 整圈平均 IoU | 补充轨迹 ≤ 5% | 结论 |
| --- | ---: | ---: | --- |
| [起点](../baseline/orbit-diagnostics.json) | 91.24054% | 26/42 | 原实测屏和四支柱保持 |
| [外挂筒、侧控、翼板](fittings/comparison.png) | 91.31613% | 30/42 | [未采用](fittings/audit.json)，黄翼超差，接合松开 |
| [连接位置修正](seat/comparison.png) | 91.29844% | 30/42 | [未单独采用](seat/audit.json)，78 处原接触均保持，黄翼仍有一点超差 |
| [小喷口、提手](pods/comparison.png) | 91.33771% | 35/42 | [继续调整](pods/audit.json)，327 处原接触保持，黄翼和回环各一点超差 |
| [后喷口、黄翼和筒尾箍](rim/comparison.png) | 91.36499% | 37/42 | [未采用](rim/audit.json)，主轮廓和回环均回到限内，筒内衬仍需贴合 |
| [边框、螺钉、筒盖和标字](trim/comparison.png) | 91.36046% | 38/42 | [保留改动](trim/audit.json)，349 对原接触、铭牌及六个字符贴合，余下 4 条超差均在机壳 |

第一轮将外挂筒等比加大 10%，左侧按键盘半径从 16 增至 18.8 mm，右侧旋钮底座半径从 18 增至 19.5 mm，减小突出量。两侧翼板各自绕安装座转动，翼板附属件随动。第 210 帧黄翼取点 (715,155) 达到 5.024%。筒内衬和线缆护套分离 0.597 mm，左翼骨架和音箱颈部分离 1.118 mm。两处中文名保存时正确，FreeCAD 26.3.0 重新打开后出现问号。后续保存把 XML 非 ASCII 字符写作等价字符引用，核对解析结果，逐件比对重开后的名称。首轮原始失败记录仍保留。

调整外挂筒和翼板安装位置后，重开名称无变化。第 210 帧右侧黄翼原超差点回到限内，但 (698,319) 仍偏 5 px，超过当帧容差 4.98 px。关联设计的筛查以保存模型的固定投影为准。

小喷口仅整体平移、转动和缩放时，按网格初筛，整圈会损失约 0.19 个百分点。改用原根箍和重新放样的外罩，末端每侧保留 14 片开槽叶片、14 道加强筋、28 根圆边压条和中央封片。握把、缠带及套筒一同调整，再随两支臂定位。第 60 帧回环 (651,693) 从 14.14 px 降到 8.06 px，另一点 (533,669) 受筒尾箍遮挡达到 9.22 px，整组最大 5.18%。五条小喷口轨迹及握把轨迹均在 5% 内。试作没有替换正式文件。

后喷口采用偏心椭圆卷边，保留通孔，警示三角内的感叹号由实体切出。黄翼的横向弦长缩短 1.2%，连同翼板附件一起调整。外挂筒相对起点放大 13%，尾箍再相对缩小 7%。原 17 条主轮廓、4 条侧口沿和 6 条回环均不超过 5%，三条后喷口轨迹也回到限内。第 60 帧小喷口端点 (731,638) 受遮挡，最大误差由 7.07 增至 14.14 px。340 对原接触中筒内衬与线缆护套分离 0.0333 mm。保留这次失败的记录。

筒身沿 Y 回移 0.16 mm。筒头圆盖和四条筋的轴向长度相对上轮缩短 16.3%，三颗灯珠、镜片和灯环整体移位并保持尺寸。若对灯珠也作同样的非等比缩放，OCCT 会报曲面连续性错误，已排除此做法。第 60 帧小喷口最大误差降至 7.07 px（3.97%），整圈平均比上一轮少 0.00453 个百分点。保留这一调整，避免沿用已分离的筒内衬。开关铭牌与 ON–OFF 六个字符共用原有配色，新添两个顶层中文对象及七个实体。前框调整仅作用于内缘回转及外饰带，肩部螺钉改为横向圆端槽。实测屏、可视区和装饰罩维持原样。

## 重建与复测

在仓库根目录运行。工具依赖见[复现说明](../../../docs/drone-overlay-comparison.md)。使用本机独立 FreeCAD GUI 进程和空目录，不操作当前打开的设计。若改用首轮 fittings 参数，预期在接触读回处返回非零，仍可在检查读回 JSON 后执行复测。重放时中文名已受保护。原始归档不会被覆盖。

```sh
work=$(mktemp -d)
git show 4e9bba4:cad/vintrox.FCStd > "$work/base.FCStd"
recipe=cad/comparison/iterations/pods/parameters.json
tools/build_drone_candidate.sh "$work/base.FCStd" "$recipe" "$work/trial"
tools/review_drone_model.sh "$work/trial/model/candidate.FCStd" "$work/trial/review"
tools/check_drone_display.sh "$work/trial/model/candidate.FCStd" "$work/trial/review/meshes.json" "$work/capture"
mkdir "$work/evidence"
cp "$recipe" "$work/evidence/parameters.json"
/Applications/FreeCAD.app/Contents/Resources/bin/python tools/archive_drone_iteration.py "$work/trial" "$work/evidence"
```

FCStd、STEP 内含保存时间和文档元数据。哈希用来关联同一次运行，重建后还需比较实体、可见对象、颜色、接合、投影和逐帧结果。已有接触检查核对涉及改动件的原接触对，不能排除新增干涉或证明配合、壁厚、强度与可打印性。未采用的试作不复制整套大文件。
