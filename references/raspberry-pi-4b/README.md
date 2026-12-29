# Raspberry Pi 4B 官方机械资料

[返回配件索引](../README.md) · [名义尺寸与局部基准](../../docs/validation.md#14-pi-4b-官方名义尺寸) · [硬件清单](../../docs/hardware.md)

## 来源

| 资料 | 来源与用途 |
| --- | --- |
| [官方机械图 PDF](raspberry-pi-4-mechanical-drawing.pdf) | [Raspberry Pi 官方原文件](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf)；2026-10-18 获取，原样归档 |
| [Raspberry Pi 4 Model B 产品简报](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-product-brief.pdf) | 2026-12-29 核对 2026 年 10 月版 Overview 板照与规格。以排针在上、网口在右上为准，右侧中间是蓝色 USB 3 双层座，下方是 USB 2 双层座 |
| [官方文档：Raspberry Pi 4 Model B](https://www.raspberrypi.com/documentation/computers/sbcs.html#raspberry-pi-4-model-b) | 官方机械图及 DXF 的在线入口；用于后续核对资料更新 |

板框、孔径、孔距及局部基准统一登记在上述测量清单，不在本页重复维护数值。信息状态为**官方名义尺寸已取得，已有实物待复核**；不是项目实测记录。

## 使用边界

官方图可用于布局和支架草模；部件公差、实物版本、实际散热器、板底突出物、连接器与线缆占位仍需核对。图纸中的器件高度不等于带散热器和线缆的完整装配高度；不得只用 PCB 板框尺寸冻结安装空间或加工尺寸。

对照机械图，板内局部纵坐标 9、27、45.75 mm 依次对应 USB 2、USB 3 和网口中心。[占位研究](../../cad/layout/README.md)按此将有源集线器接到 USB 3 一侧，另给 USB 2 至独立 DAC 的线缆留空间。具体层位、插头和走线为试放，待实物复测及 USB 拓扑核对。

本目录 PDF 为 Raspberry Pi 官方资料，权利归原权利人；归档不改变其许可，不自动适用本仓库 MIT License。
