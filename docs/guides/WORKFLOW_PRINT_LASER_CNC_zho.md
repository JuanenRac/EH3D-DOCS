# 3D 打印、激光和 CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*本译文未经母语者审校。*

**本页内容从未在真实的打印机、激光或 CNC 上运行过；有人在屏幕上看到过 PHOENIX 各程序的窗口运行良好，但没有逐项检查。** 通过程序检查的文件并不等于对你的机器安全的文件。

完整示例：[从 CAD 零件到 3D 打印文件](../tutorials/TUTORIAL_CAD_TO_3DP_zho.md)以及[在激光和 CNC 上做一块板](../tutorials/TUTORIAL_LASER_AND_CNC_zho.md)。

## 3D 打印（EH3D-PHOENIX-3DP，`phoenix-3dp`）

它读取 STL、OBJ 和 3MF，用自带的小型切片器切片，并为 Marlin、Klipper、RepRapFirmware 和 Bambu 方言写出 G 代码。打印机配置来自公开数据，没有一个在打印机上试过。

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

超出配置允许范围的温度或速度会被拒绝，而不是被截断。`--process draft|standard|fine|strong` 选择起始工艺，`--set "key=value;key=value"` 修改设置。与打印机的连接（Moonraker、OctoPrint、Bambu）只针对模拟器试过，与 Bambu 打印机的直连默认关闭所有指令。服务器也可以**只读**监视打印机（[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_zho.md)）。

## 激光（EH3D-PHOENIX-LASER，`phoenix-laser`）

它雕刻图片，切割或填充 SVG、DXF 和 LBRN2 图纸。

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

在设置文件中设定每个图层的功率、速度、遍数和光束宽度（该仓库的 `docs/vector-settings.md`）；`verify` 按你给出的限值检查程序。请先在废料上做校准网格。激光需要外罩、合适的护目镜、适合材料的通风和有人看守；有些材料会释放有毒烟气，禁止切割。本套件的任何软件都不知道光束下面是什么。

## CNC（EH3D-PHOENIX-CNC，`phoenix-cnc`）

窗口默认驱动**模拟**机器：位置、点动、置零、回原点、可暂停和停止的 G 代码程序，以及在台面上绘出的路径。

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

模拟机器只接受直线运动：圆弧、固定循环和探测在纸面上检查和计时，含有它们的程序在模拟器上会停在该行。串口只为 GRBL、grblHAL 或 Marlin 打开；它们都只针对模拟器试过。窗口中的急停不是安全回路。

### 先检查程序（EH3D-CAM-DEBUGGER）

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

它报告时间（上限）、扎入材料的快速移动、超出台面的移动、主轴停转时的切削以及刀头越过压板。有警报时以 1 结束，只有警告时以 3 结束。

## 图纸从何而来

EH3D-PHOENIX-CAD（`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`）制作外壳和零件；没有其他 CAD 程序打开过它的文件，也没有用它们打印或加工过任何东西。见该仓库的 `docs/EXPORT.md`。
