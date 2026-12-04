# 实施路线图

以分阶段、可验证、可回退为原则。当前优先完成现有部件测绘、接口互通和外观证据闭环，再冻结制造尺寸。

## M0 定义与测绘

- [x] 确认 VINTROX 一体式媒体电脑定位。
- [x] 确认 Drone 外观优先、3D 打印、不采用木制材料。
- [x] 建立 v452 真实 CAD、固定相机、叠加和轮廓差异交付包。
- [ ] 补齐光驱、显示屏驱动板、移动存储和音箱的型号与尺寸测绘。

## M1 核心硬件互通

- [ ] 确认 MATSHITA UJ-898 接口、桥接适配和供电。
- [ ] 在临时支架验证顶部垂直进碟、读盘、播放和退盘。
- [ ] 在 Raspberry Pi/Linux 上完成 CD-DA 播放、暂停、跳曲和退盘。
- [ ] 核实显示屏驱动板输入、供电、分辨率和交互能力。
- [ ] 验证移动存储与光驱并发访问。

## M2 音频与供电

- [ ] 验证独立 DAC、内置 L/R 功放和外部 RCA Line Out。
- [ ] 测量左右扬声器尺寸、阻抗、功率和固定方式。
- [ ] 选择并验证背面低音单元、声腔、低通和独立功放通道。
- [ ] 测量启动峰值、运行功耗、温升和光驱振动影响。
- [ ] 验证 USB-C PD、电池保护、电源切换、充电运行和低电量关机。

## M3 软件体验

- [ ] 锁定 Linux 发行版和播放引擎。
- [ ] 实现 Disc、Library、Online、Apps、Settings 入口。
- [ ] 验证媒体播放、网络、设备状态和正常关机。

## M4 机械与制造

- [ ] 按实测部件完成整机内部布局和总包络。
- [ ] 验证四根支柱夹紧、止退、打印根部强度、脚垫共面和稳定性。
- [ ] 完成声学腔体、隔振、散热和维护开口设计。
- [ ] 确认打印机成型空间、材料、分件方向和装配公差。
- [ ] 输出可打印分件并完成小样验证。

## M5 原型整机

- [ ] 完成 3D 打印外壳、固定结构和模块装配。
- [ ] 完成 CD、显示、音频、网络、电池和热测试。
- [ ] 记录 BOM、接线图、软件配置、装配步骤和实物照片。

## 当前外观进展

v455 保留四根支柱、单侧外挂筒、屏幕侧控件、格栅和轮心标记，将 28 件 `LowerPodRib` 的局部切向比例设为 0.98。视频十方位、静态七图和接触表十格平均轮廓 IoU 分别为 86.87544%、83.03636% 和 90.92498%。当前保存模型继续覆盖 17 组主要部件、140 个取点，其中 13/17 组的最大取点偏差在投影屏幕宽度 5% 内，喷口叶片的部分视频方位和静态图 05 超出该阈值。当前三组整机评分仍未达到视频 90% 目标。[v455 正式比较包](../cad/drone-concept/comparison/v455-lower-pod-rib-tangent/README.md)

v456 前罩横向比例 `0.98` 候选已完成保存 CAD、STEP、独立读回和视频十方位、静态七图、接触表十格固定相机复测。静态图平均略有改善，但视频和接触表回退，暂不采用。[研究报告](../cad/drone-concept/comparison/v456-front-brow-x0p98-study/study-report.json)

v457 内衬后移 `1 mm` 候选以及 v458/v459 喷口叶片组合比例 `0.88`、`0.89` 候选均完成保存读回和三组固定相机复测。组合候选改善视频和静态图但接触表回退，v457 静态图略退，均暂不采用。[v457 研究报告](../cad/drone-concept/comparison/v457-liner-setback1mm-study/study-report.json) · [v458 研究报告](../cad/drone-concept/comparison/v458-combined-petal088-study/study-report.json) · [v459 研究报告](../cad/drone-concept/comparison/v459-combined-petal089-study/study-report.json)

v460 仅收缩镜像对称的 6 组喷口叶片，完成保存读回和三组固定相机复测，三组均未超过 v455，暂不采用。[研究报告](../cad/drone-concept/comparison/v460-half-petal088-study/study-report.json)

v461 底部回环半径 3.0 mm 候选完成保存读回和三组固定相机复测，三组均低于 v455，暂不采用。[研究报告](../cad/drone-concept/comparison/v461-loop-radius30-study/study-report.json)

v462 屏框每边收缩 0.5 mm 候选完成保存读回和三组固定相机复测，视频和接触表低于 v455，暂不采用。[研究报告](../cad/drone-concept/comparison/v462-bezel-contract0p5-study/study-report.json)

v463 屏框每边外扩 0.5 mm 候选完成保存读回和三组固定相机复测，视频和接触表略有改善但静态图回退，暂不采用。[研究报告](../cad/drone-concept/comparison/v463-bezel-expand0p5-study/study-report.json)

v464 屏框每边外扩 0.1 mm 候选完成保存读回和三组固定相机复测，三组指标与 v455 相同，记录为低于当前图像采样分辨率的研究结果。[研究报告](../cad/drone-concept/comparison/v464-bezel-expand0p1-study/study-report.json)

v465 前脸颊横向比例 0.98 候选完成保存读回和三组固定相机复测，视频略退、静态不变、接触表略升，暂不采用。[研究报告](../cad/drone-concept/comparison/v465-front-cheek-contract0p98-study/study-report.json)

v466 前脸颊横向比例 1.02 候选完成保存读回和三组固定相机复测，视频和接触表回退、静态不变，前脸颊双向筛选均暂不采用。[研究报告](../cad/drone-concept/comparison/v466-front-cheek-expand1p02-study/study-report.json)

v467 天线横向比例 0.98 候选完成保存读回和三组固定相机复测，视频和接触表略退、静态图略升，暂不采用。[研究报告](../cad/drone-concept/comparison/v467-antenna-xcontract0p98-study/study-report.json)

v468 天线截面半径 1.1 mm 候选完成保存读回、颜色与可见性审计、STEP 导出和三组固定相机复测。恢复保存 GUI 资源后视频、静态图和接触表均低于 v455，暂不采用。[研究报告](../cad/drone-concept/comparison/v468-antenna-r11-study/study-report.json)

v469 喷口叶片末端轴向因子 1.35 候选完成保存读回、彩色 STEP 审计和三组固定相机复测。三组均低于 v455，且有 2 处末端接触退化，暂不采用。[研究报告](../cad/drone-concept/comparison/v469-petal-axial135-study/study-report.json)

v470 镜像喷口叶片末端轴向因子 1.15 候选完成保存读回和三组固定相机复测。变化处于图像采样噪声范围，暂不采用。[研究报告](../cad/drone-concept/comparison/v470-petal-pair-axial115-study/study-report.json)

v471/v472 镜像喷口叶片组合候选完成保存读回和三组固定相机复测。v472 视频、接触表略升但静态图回退，暂不采用。[研究报告](../cad/drone-concept/comparison/v472-petal-four-combo-study/study-report.json)

v473 叶片 7/9 轻量轴向因子 1.08 候选完成保存读回和三组固定相机复测。视频略升但静态和接触表未共同改善，暂不采用。[研究报告](../cad/drone-concept/comparison/v473-petal-pair79-axial108-study/study-report.json)

v450 回环半径候选已完成保存读回、实体、支柱保护和十方位固定相机复测。2.8 mm 与 3.2 mm 候选的平均视频 IoU 均低于 v449，暂不采用。[筛选报告](../cad/drone-concept/comparison/v450-underbody-loop-radius-study/study-report.json)

v451 喷口中段深度候选已完成视频十方位和静态七图复测。2–4 mm 候选视频略有改善，但静态平均均回退，暂不采用。[筛选报告](../cad/drone-concept/comparison/v451-nozzle-depth-study/study-report.json)

v453 喷口切向比例 `0.88` 候选已完成保存 CAD、STEP 和视频十方位、静态七图、接触表十格固定相机复测。视频和静态平均略有改善，但接触表回退，暂不采用。[研究报告](../cad/drone-concept/comparison/v453-petal-tangential-0p88-study/study-report.json)

v454 喷口切向比例 `0.86` 候选已完成保存 CAD、STEP、独立读回和视频十方位、静态七图、接触表十格固定相机复测。视频和静态平均略有改善，但接触表回退，暂不采用。[研究报告](../cad/drone-concept/comparison/v454-petal-tangential-0p86-study/study-report.json)


v473 叶片 7/9 轻量轴向因子 1.08 候选完成保存读回和三组固定相机复测，未形成三组共同改善，暂不采用。[研究报告](../cad/drone-concept/comparison/v473-petal-pair79-axial108-study/study-report.json)


v474/v475 叶片 7/9 细步长候选完成保存读回和三组固定相机复测，未形成三组共同改善，暂不采用。[研究报告](../cad/drone-concept/comparison/v475-petal-pair79-axial104-study/study-report.json)

v476 和 v477 分别验证了两种喷口叶片凹槽窗口。两种候选均通过保存读回及彩色 STEP 逐实体检查，三组固定相机平均 IoU 均低于 v455。[v476](../cad/drone-concept/comparison/v476-petal-inner-window-b-study/README.md) · [v477](../cad/drone-concept/comparison/v477-petal-inner-window-a-study/README.md)

v478 验证喷口绕安装点的 −1° 和 +1° 俯仰。两种姿态均通过 11 处后壳连接检查和 1045 个彩色 STEP 实体读回。视频十方位 IoU 均下降，v455 继续作为正式模型。[v478 研究包](../cad/drone-concept/comparison/v478-nozzle-pitch-study/README.md)

v479 将前罩内衬高度分别缩至 96% 和 92%。两个候选均保持与前罩接触，静态图和接触表平均 IoU 均回退，继续采用 v455。[v479 研究包](../cad/drone-concept/comparison/v479-brow-liner-height-study/README.md)

v480 对两侧小喷口外壳做径向比例试验。97% 候选出现两处约 0.394 mm 的口环间隙，103% 候选未通过几何检查。[v480 研究包](../cad/drone-concept/comparison/v480-lower-pod-shell-scale-study/README.md)

v481 对底部托壳做前后长度试验。97% 候选在视频和接触表略有改善，静态图平均分微降。103% 候选三组均回退。两种候选通过保存读回和 STEP 实体检查，正式模型继续采用 v455。[v481 研究包](../cad/drone-concept/comparison/v481-belly-pan-depth-study/README.md)

v482 用视频邻帧视差约束镜像叶片 1 和 3 的轴向试作。约 1.9 mm 和 6.1 mm 的延伸均通过保存实体和接触检查。三组整机 IoU 均回退，部件观测仍为 13/17 组达标。[v482 研究包](../cad/drone-concept/comparison/v482-petal-parallax-study/README.md)

v483 比较了完整恢复 v449 叶片及 0.97、0.94 两种切向比例。完整恢复使 17 组既定观测均进入 5% 以内，候选的高级几何检查发现第 8 号叶片自交，正式交付采用 v455。[v483 研究包](../cad/drone-concept/comparison/v483-petal-profile-study/README.md)

v484 保留第 2 号叶片的 v455 几何，合并第 8 号叶片本体的重叠实体，独立读回未发现新增高级几何错误或接触间隙回退。前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 9.56%。视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 86.81139%、82.95864% 和 90.90789%。[正式比较包](../cad/drone-concept/comparison/v484-petal-profile-repair/README.md) [回环复测](../cad/drone-concept/comparison/v484-petal-profile-repair/visible-loop-edges.json)

v485 用视频口环取点调整两侧底部小喷口姿态。三组固定相机平均 IoU 小幅上升，左回环最大偏差降至投影屏宽的 7.94%。保存读回和逐实体颜色检查通过。[v485 比较包](../cad/drone-concept/comparison/v485-small-pod-pose/README.md)

v486 对右侧底部回环做 92% 和 80% 两档横向缩放。选用 92%，以保留第 120 帧的取点容差。三组平均 IoU 均较 v485 上升，左回环的历史取点仍超差。[v486 比较包](../cad/drone-concept/comparison/v486-right-loop-width/README.md)

v487 根据跨方位轮廓取样试作前罩两侧下端 R5 mm 圆角。几何读回通过，三组平均 IoU 均小幅下降，继续采用 v486。[v487 试作](../cad/drone-concept/comparison/v487-brow-tip-roundover-study/README.md)

v488 将两侧提手支臂绕根部向内转 1°。几何与接触检查通过，三组固定相机平均 IoU 均回退，保留 v486。[v488 试作](../cad/drone-concept/comparison/v488-handle-inward-study/README.md)

v489 对第 0、1、3、4 号喷口叶片组切向缩窄 2%。三组整机平均 IoU 略升，部件取点由 17/17 降至 13/17 组达标，正式版采用 v486。[v489 试作](../cad/drone-concept/comparison/v489-petal-width-study/README.md)

v490 用后侧五帧区分侧圆环和格栅暗面与回环外缘。左回环缩窄至 90% 的两种试作复测后，仍有第 60 帧 7.94% 超差，三组正式比较各有回退，正式版采用 v486。[v490 试作](../cad/drone-concept/comparison/v490-left-loop-width-study/README.md)

v491 将右回环由 92% 进一步缩至原宽的 86%。三组平均 IoU 均小幅提升，第 120 帧右回环最大偏差 4.38%，左回环的历史超差仍为 7.94%。[v491 比较包](../cad/drone-concept/comparison/v491-right-loop-refinement/README.md)

v492 试作将两侧小喷口的 28 片叶片切向缩至 96%。三组平均 IoU 小幅上升，28 处端面边界改变且 60 对接合间隙扩大。正式模型采用 v491。[v492 试作](../cad/drone-concept/comparison/v492-small-pod-rib-width-study/README.md)

v493 将前罩和内衬横向扩至 102%。第 270 帧及视频均值改善，静态七图平均 IoU 下降 0.05506 个百分点，正式模型采用 v491。[v493 试作](../cad/drone-concept/comparison/v493-brow-width-study/README.md)

v494 将前罩总成宽度扩至 101%、深度缩至 98%，视频和接触表均值高于 v491，静态七图均值仍低 0.02114 个百分点。正式模型采用 v491。[v494 试作](../cad/drone-concept/comparison/v494-brow-proportion-study/README.md)

v495 将两套小喷口总成各下移 2 mm。保存模型与腹板的搭接仍为正，三组固定相机 IoU 均下降，正式版采用 v491。[v495 试作](../cad/drone-concept/comparison/v495-small-pod-height-study/README.md)

v496 将右回环横向缩至原宽的 84%。三组平均 IoU 小幅上升，第 120 帧右回环偏差升至 4.57%，采用 v491。[v496 试作](../cad/drone-concept/comparison/v496-right-loop-width-study/README.md)

v497 试作右回环底段纵向剪切 2 mm 和 4 mm。两档通过保存几何和接合检查，视频和接触表均值下降，正式版采用 v491。[v497 试作](../cad/drone-concept/comparison/v497-right-loop-shear-study/README.md)

v498 复测两侧小喷口的保存端面和口环，用视频口环拟合结果的一半作镜像姿态试验。三组平均 IoU 下降，正式版采用 v491。[v498 试作](../cad/drone-concept/comparison/v498-small-pod-residual-pose-study/README.md)

v499 复测提手下方两条亮边并试作将后排顶筋降低 1.2 mm。后侧六帧均值略升，三组正式固定相机比较均下降，采用 v491。[v499 试作](../cad/drone-concept/comparison/v499-rear-roof-rib-study/README.md)

v500 分别将左侧方向盘内收 1 mm 和 0.5 mm。两档三组整机均值均小幅上升。第 55 帧留出点在两档中均首先命中屏框，正式版采用 v491。[v500 试作](../cad/drone-concept/comparison/v500-direction-pad-inset-study/README.md)

v501 缩短两侧小喷口叶片末段约 1.14 mm。16 个端面取点的均方根偏差从 5.38 px 降到 4.76 px。三组固定相机均值及整圈 60 方位均值提高，静态图 05 的纹理复核得分小幅下降。[v501 正式比较包](../cad/drone-concept/comparison/v501-small-pod-terminal/README.md)

v502 镜像裁切两侧提手支臂、嵌面和端箍。第 150、160 帧端缘平均偏差分别降到 8.58 px 和 8.25 px，整圈 60 方位平均 IoU 为 86.79053%。[v502 正式比较包](../cad/drone-concept/comparison/v502-handle-end-profile/README.md)

v503 试作将两侧侧圆环轴颈中段半径由 27 mm 收至 24 mm。视频十方位均值小幅增加，接触表和后侧六方位小幅回退。正式模型采用 v502。[v503 轴颈试作](../cad/drone-concept/comparison/v503-hub-neck-study/README.md)

v504 试作将两侧口沿向内延伸 1.5 mm。第 30 帧左口沿八个邻帧点的平均表面距离下降，第 240 帧右口沿六个点的表面距离增加。第 30 帧可见口沿的最大偏差为屏宽 8.89%。正式模型采用 v502。[v504 口沿试作](../cad/drone-concept/comparison/v504-side-lip-depth-study/README.md)

v505 将两侧侧圆环口沿径向加宽 1.5 mm。第 30 帧最大偏差从屏宽 8.05% 降至 4.69%，四个口沿方位的 56 个原取点达标。整圈平均 IoU 为 86.79022%。[v505 正式比较包](../cad/drone-concept/comparison/v505-side-lip-profile/README.md)

v506 将右侧护壳与桥接板的下缘抬高 3 mm。第 160 帧七个取点的平均偏差由 1.96 px 降至 1.14 px，整圈 60 方位平均 IoU 为 86.79212%。[v506 比较包](../cad/drone-concept/comparison/v506-right-cheek-lower-edge/README.md)

v507 将红翼后缘中段内收最多 0.75 mm。前罩、翼板和大喷口的 140 个原取点均在投影屏宽 5% 内，整圈均值升至 86.80342%。[v507 比较包](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/README.md)

v508 将前罩后段顶面降低最多 2 mm，保留前口位置。整圈 60 方位平均 IoU 升至 86.82083%。[v508 比较包](../cad/drone-concept/comparison/v508-brow-rear-deck/README.md)
