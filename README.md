# VINTROX

**一体式媒体电脑**

VINTROX One 是一台正在设计的一体式媒体电脑。计划用 Raspberry Pi 4B 驱动 iPad 拆机屏，接入实体 CD 光驱和移动硬盘，支持 CD 和本地影音播放、联网及 Linux 应用。内置电池、侧向立体声和外部双声道 RCA 输出都是首代需求。

## 项目进展

- **当前外观**按实测平面屏建立比例。保留四支柱、红翼侧外挂筒、屏幕两侧控件和格栅，[一大两小三只喷管](cad/comparison/nozzles/README.md)保留错位的内外叶瓣，两个小喷管管身改为椭圆截面过渡到圆形喷嘴座。模型用于造型与布局评审，尚未完成打印分件。[小喷管管身对照](cad/comparison/nozzles/body.png) · [视频十帧](cad/comparison/nozzles/turntable.png) · [喷嘴改前与改后](cad/comparison/nozzles/comparison.png) · [侧控与格栅近景](cad/comparison/studio-comparison/fittings.png) · [FreeCAD 模型](cad/vintrox.FCStd) · [彩色 STEP](cad/vintrox.step) · [八方位总览](cad/renders/orbit-board.png)
- **参考对照**覆盖 Alexander Shevchuk 的 Drone [全部图片与转台视频](references/alexander-shevchuk-drone/README.md)。整圈 60 方位平均 IoU 为 91.53738%，87 项固定记录加权均值为 91.42767%，较起点高约 0.29684 个百分点，未达 95%。原有 292 个测点和新增 158 个喷管测点各组都在投影屏宽的 5% 内，补充轨迹 40/42 通过，两处后护板亮边仍超差。[叠加与差异](cad/comparison/README.md) · [模型与验证边界](docs/drone-concept.md)
- **内部布局**保留正式外观，单独试放硬件和线束。原壳与 8 个占位相交，候选局部让位后 65 个常驻占位之间及其与候选壳之间均无正体积交叠。三个检修开口已做刚体扫掠，台架优先试[保留短线的分组前抽](docs/internal-layout.md#连线前抽)。实际装配待验证。[内部装配 FCStd](cad/vintrox-layout.FCStd) · [局部彩色 STEP](cad/vintrox-layout-parts.step) · [布局和检修顺序](docs/internal-layout.md)
- **硬件**已记录屏幕本体、SSK 外接存储和光驱的部分尺寸。用户在 Pi 4B 上为 USB 光驱补充辅助供电后恢复读盘。该次记录缺少光驱与桥接器型号，UJ-898 顶部竖直进退盘、CD-DA 播放和硬盘并发访问仍待台架验证。[测绘记录](docs/validation.md) · [光驱现场记录](docs/usb-optical-drive.md)
- **软件与整机**已有 Debian 光驱命令行工具。整机媒体界面仍在规划，按实测件定型、打印分件和整机联调尚未完成。[光驱工具用法](docs/usb-optical-drive.md) · [实施路线图](docs/roadmap.md)

外壳与内部固定结构计划采用 3D 打印。造型优先，音质允许让步。背面朝后下方的大喷口预留低音单元，与侧向 L/R 组成内置 2.1。低音单元、声腔和功放通道待选型。

![Drone 外形评审草模](cad/renders/hero.png)

[![合壳与内部试放](cad/layout/overview.png)](docs/internal-layout.md)

## 当前基线

| 子系统 | 已确认需求或信息 | 当前方案及待验证项 |
| --- | --- | --- |
| 主控 | 已有 Raspberry Pi 4B | 继续复用，内存/系统与整机性能待记录 |
| CD | 已有 MATSHITA DVD-R UJ-898，原机工作正常；用户报告 USB DVD 光驱补充辅助供电后已恢复读盘 | 桥接器/受测光驱型号、供电来源仍需记录；顶部垂直进碟及 CD-DA 播放待验证 |
| 显示 | 已有 iPad 拆机屏及驱动板，支持 HDMI、Type-C 视频和供电 | 面板本体用户测量210 × 160 × 2mm；背面排线板及边界见[测绘记录](docs/validation.md#17-屏幕与背面排线电路板测量口述)；可视区按用户指定200 × 150mm建模；Pi走HDMI，屏幕独立供电；触摸未知 |
| 存储 | 已有 SSK 外接存储；含外壳尺寸已登记为[用户测量口述](docs/validation.md#18-ssk-外接存储含外壳尺寸用户口述) | 保留现有设备，内部固定且可拆卸；插接/安装净空待补，不预设其为 SSD |
| 音响 | 左右声道各 4Ω、额定 10W、峰值 18W | 装在机身左右侧面向外发声，保留原音箱优先 |
| 新增低音 | 背面朝后下方的大喷口内增加低音单元，造型优先 | 单元、声腔、低通、独立功放通道与供电未定；不沿用 L/R 的额定值 |
| 音频链路 | 内置音响 + RCA Line Out | 独立 DAC；小型 TPA3118D2 板优先候选，TPA3116D2 备选 |
| 电源 | 内置电池、整机 Type-C 电源输入 | USB-C PD + 电源路径管理 + 电池 + 分路稳压；具体模块未定 |
| 外壳与固定结构 | 科技、现代、个性；3D 打印制造 | 按屏幕尺寸调整参考造型比例；侧向发声、顶部进碟候选保留；已完成独立外形草模和内部试放，固定结构与制造分件待完成 |
| 系统 | CD、本地影音、网络、应用 | Linux + 媒体界面，保留桌面/应用入口，技术栈未定 |

## 布局与电源的约束

- 正面以屏幕为比例起点，优先还原前罩、提手、翼板、侧面圆环与喷口；允许整体包络为造型增加。
- 两个音箱位于屏幕后方的左右侧，利用深度布置；不是在屏幕两旁增加正面扬声器区域。
- 屏幕后竖直光驱、顶部吸入式进碟是当前优先验证布局，尚未确认 UJ-898 竖装可靠性。
- 最新外观参考为本地 Drone 素材，新增背面低音的边界见[机箱设计](docs/enclosure.md#9-drone-外形还原与背面低音)。
- 不冻结外形尺寸。早期约 270 × 210 × 170mm 的草案及已移除的 `vintrox-terminal` 终端草案均不得用于加工。
- Type-C 是外部接口要求，不要求整机只用 5V；PD 档位、电池和转换电路必须匹配。
- 插拔外部电源时不中断运行是设计目标；普通“边充边放”充电宝不等于已验证的 UPS。

当前模型可随普通 Git 检出，不依赖 GitHub LFS。固定相机对照和历史试作分别见[外观对照](cad/comparison/README.md)与[归档说明](docs/storage-cleanup.md)。

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [愿景与定位](docs/vision.md) | 品牌、产品体验与首代边界 |
| [需求与验收](docs/requirements.md) | 功能、体积、供电与验收要求 |
| [总体架构](docs/architecture.md) | 数据流、软件与接口关系 |
| [硬件清单](docs/hardware.md) | 已有资产、候选 BOM、选型边界 |
| [配件参考资料](references/README.md) | 光驱、USB 转接器与音箱图片、来源及待核对项 |
| [音频系统](docs/audio-system.md) | 4Ω/10W 音箱、DAC、功放与 RCA |
| [USB CD/DVD 光驱](docs/usb-optical-drive.md) | Debian 13 安装、GUI、读取、供电排障及幂等工具脚本 |
| [电源与电池](docs/power-system.md) | PD、充电、电源切换、功耗和续航 |
| [机箱设计](docs/enclosure.md) | 参考外形还原、侧向音响、后部低音与顶部进碟 |
| [Drone 外形草模](docs/drone-concept.md) | 外观模型、低音喷口占位、原生颜色、整圈对照和验证边界 |
| [内部布局与检修](docs/internal-layout.md) | 真实屏幕、光驱和线束试放，三个开口、拆装顺序与待测项 |
| [测量与验证](docs/validation.md) | 尺寸表、联调步骤和记录模板 |
| [实施路线图](docs/roadmap.md) | 分阶段交付与下一步 |
| [设计决策](docs/decisions.md) | 已确认方向、候选和替代旧方案 |

## 开发原则

复用已有硬件，先完成接口与功耗测试，再确定电池和机箱。商品标称值、用户确认信息和整机实测结论分别记录；不把峰值功率当成持续功率，不把推算尺寸当成加工尺寸。优先标准接口、可拆卸模块和可维护结构。

## License

仓库现有 [MIT License](LICENSE) 保持不变。第三方参考图片、视频与商品截图归属原权利人，仓库的 MIT 许可不涵盖这些素材。
