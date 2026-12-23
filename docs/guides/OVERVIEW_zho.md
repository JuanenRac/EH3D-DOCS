# 概览：哪个程序做什么，以及它们如何连接

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*本译文未经母语者审校。*

EH3D 是面向小型工坊的一组独立程序。每个程序单独就有用；它们交换**文件**，驱动机器的程序还可以把工作发送到同一台**服务器**。每个仓库位于 `https://github.com/JuanenRac/<name>`；带发行版的完整列表见[套件地图](../SUITE_MAP.md)。这里的任何内容都没有在机器上运行过作业：见[指南首页](README_zho.md)。

## 按你要做的事

| 你想要 | 程序 | 命令或窗口 |
|---|---|---|
| 绘制原理图和电路板 | EH3D-PHOENIX-PCB | `phoenix` |
| 绘制外壳或机械零件 | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| 查看 Gerber 和钻孔文件 | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| 铣削电路板铜层（隔离） | EH3D-ISOCAM | `eh3d-isocam` |
| 在 Bungard CCD 上钻孔 | EH3D-DRILLPRO 或 EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| 在 Bungard CCD 上铣电路板外形 | EH3D-ROUTEPRO 或 EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| 切割锡膏钢网 | EH3D-STENCILCAM | `eh3d-stencilcam` |
| 规划元件贴装 | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| 3D 打印 | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| 用激光雕刻或切割 | EH3D-PHOENIX-LASER | `phoenix-laser` |
| 在 CNC 上运行 G 代码程序 | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| 为不平的台面修正 Z | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| 运行前检查 G 代码程序 | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| 在图片中寻找基准点 | EH3D-VISION-STUDIO | `eh3d-vision` |
| 管理刀具及其磨损清单 | EH3D-TOOL-MANAGER | `eh3d-tools` |
| 从一个地方启动各程序 | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

围绕设计工具的仓库（验证器、热仿真、制造配置文件、设计历史、项目护照、元件数据库、实验室桥接、设计探索器和验证实验室）是带命令行的早期库，只在其自身测试生成的数据上试过。EH3D-HYDRA-BRIDGE 处于计划阶段：有一份带标识的契约提案，还没有适配器。

规划工具 `drillpro-plan` 和 `routepro-plan` 需从源码构建；发行包中包含带界面的程序。

## 各部分如何连接

```text
 design                  CAM and checks                       machine
 ------                  --------------                       -------
 PHOENIX-PCB --Gerber--> ISOCAM, STENCILCAM, GERBERVIEWER
             --drill---> ISOCAM drills -> DRILLPRO ---------.
             --outline-> ISOCAM route  -> ROUTEPRO ---------+--> Bungard CCD (RS-232, USB, or NODE-BUNGARD)
             --positions-> PHOENIX-PNP                       |
 PHOENIX-CAD --STL-----> PHOENIX-3DP --G-code--> printer     |
             --DXF, SVG-> PHOENIX-LASER, PHOENIX-CNC         |
                                                             |
 DRILLPRO, ROUTEPRO, PHOENIX-CNC, PHOENIX-LASER, ... ---> EH3D-SERVER ---> nodes, GRBL controller, simulator
                                                             ^
                  STUDIO (web), ANDROID and IOS apps, touch screens
```

箭头表示一个程序为另一个程序生成哪个文件或消息。它们并不是经过测试的链路：没有任何设计完整走过全程，读取本套件另一个程序生成的文件时应每次检查（打开它、数孔、看外形）。

## 程序共享工作的三种方式

1. **普通文件**：Gerber、Excellon、HP-GL、DXF、SVG、STL、G 代码、CSV。
2. **`.eh3d` 项目**：一个文件，每个程序一个分支；程序只写自己的分支，并在自己的成果过时时提示（[PROJECT_FILE.md](../PROJECT_FILE.md)）。
3. **服务器**：程序向 EH3D-SERVER 发送作业或保存结果，其他客户端再读取（[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_zho.md)）。没有它每个程序也能工作。

## 谁能接触机器

机器由程序直接访问（串口或节点，在其机器文件中设置），或由服务器访问。网页面板、手机应用和触摸屏只与服务器通信。没有任何配置时，DRILLPRO、ROUTEPRO 和 BUNGARD-GUI 运行在**模拟器**上，不会移动任何东西。
