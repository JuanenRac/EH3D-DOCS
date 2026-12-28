# 用户指南

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*本译文未经母语者审校。*

面向想使用本套件的人。上一级的参考页面（[SUITE_MAP.md](../SUITE_MAP.md)、[CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md)、[ARCHITECTURE.md](../ARCHITECTURE.md)）说明现有什么；本指南说明怎么用。每篇指南还提供英语、西班牙语、德语、法语、意大利语、日语和欧洲葡萄牙语版本（链接在每页顶部）；译文未经母语者审校。

| 指南 | 阅读它可以 |
|---|---|
| [OVERVIEW.md](OVERVIEW_zho.md) | 了解每个程序做什么以及它们如何连接 |
| [GETTING_STARTED.md](GETTING_STARTED_zho.md) | 在没有机器的情况下在电脑上试用本套件 |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_zho.md) | 下载发行版并核实制作者 |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_zho.md) | 从电路板生成 Gerber、钻孔、隔离、外形铣削、钢网和贴片位置文件 |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_zho.md) | 使用 3D 打印机、激光或 CNC |
| [FABRICATION_zho.md](FABRICATION_zho.md) | 把设计交给工厂、了解谁能读取、取回结果 |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_zho.md) | 运行服务器，并从网页、程序和手机登录 |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_zho.md) | 了解各电路板的作用，以及本套件的任何软件都无法保护你免受什么 |
| [SETTINGS_FILES.md](SETTINGS_FILES_zho.md) | 找到保存某项设置的文件 |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_zho.md) | 读懂退出码或拒绝原因 |

包含全部命令的分步任务在[教程](../tutorials/README_zho.md)中，其中有[树莓派 CM5 上的服务器](../tutorials/TUTORIAL_SERVER_ON_CM5_zho.md)。

本套件的术语见[术语表](../GLOSSARY.md)（英文）。

## 在任何东西运动之前请先阅读

**本套件只在电脑上测试过，没有在机器上测试过。** 唯一的例外是 EH3D-DRILLPRO 的串口协议，它驱动过一台 Bungard CCD MTC 的各轴（回参考点以及各轴的移动）。没有任何完整作业在机器上运行过。节点或触摸屏的固件从未在电路板上运行过。没有任何激光用本套件的文件烧灼过，没有打印机打印过，也没有电路板被铣削过。有人在屏幕上看到过以下程序的窗口运行良好：EH3D-GERBERVIEWER、EH3D-STENCILCAM、EH3D-VISION-STUDIO、EH3D-AUTOLEVEL、EH3D-ISOCAM、EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-BUNGARD-GUI（不包括其最新的安全改动）、EH3D-SUITE-LAUNCHER、EH3D-STUDIO 以及 PHOENIX 各程序（PCB、PNP、CAD、CNC、LASER 和 3DP）；其他程序的窗口没有在屏幕上看过。看到窗口并不能说明任何硬件情况：没有使用任何机器、相机或打印机。指南中说某项功能可用，是指其仓库的测试通过。

本套件的程序从来都不是安全系统。请保留机器及其控制器的急停、限位和防护装置，并守在机器旁。
