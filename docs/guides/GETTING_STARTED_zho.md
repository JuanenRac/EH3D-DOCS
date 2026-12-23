# 快速入门（无需机器）

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*本译文未经母语者审校。*

本页带你在电脑上从零得到第一个结果。这里的任何操作都不会移动机器。

## 1. 选择获取程序的方式

* **发行包**（不需要编译器）：下载、校验并解压：[INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_zho.md)。
* **从源码**：需要 Git 和稳定版 Rust 工具链（每个仓库的 README 写明可用的最旧版本）。请把仓库**并排克隆到同一个文件夹**，因为有些仓库按路径引用相邻仓库的代码。EH3D-COMMON 和 EH3D-CORE-LIBS 是常见的相邻仓库；ISOCAM 需要 GERBERVIEWER，ROUTEPRO 需要 DRILLPRO，服务器需要 DRILLPRO 和 ROUTEPRO，BUNGARD-GUI 需要 COMMON、DRILLPRO 和 ROUTEPRO。

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO`（在本仓库中运行）列出并克隆某个仓库所需的内容；它只在测试仓库上试过。

## 2. 查看电路板文件

在 EH3D-GERBERVIEWER 中：

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` 可用任何网页浏览器打开。使用发行包时，把 `cargo run --release --` 换成 `eh3d-gerberview`。

## 3. 生成隔离路径

在 EH3D-ISOCAM 中：

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

当发现刀具放不下的地方，或无法检查某层的一部分时，`check` 以代码 1 结束。

## 4. 在模拟器上运行钻孔程序

在 EH3D-DRILLPRO 中运行 `run.bat`（Windows）或 `./run.sh`（Linux、macOS）。没有机器文件时，作业在内置模拟器上运行。经典界面用 `Alt` 加高亮字母打开菜单；`Esc` 返回。

## 5. 打开窗口

带窗口构建的程序在无参数启动时打开窗口（从源码：`cargo run --release --features gui`，或 README 给出的窗口程序名称）。有人在屏幕上看到过以下程序的窗口运行良好：EH3D-GERBERVIEWER、EH3D-STENCILCAM、EH3D-VISION-STUDIO、EH3D-AUTOLEVEL、EH3D-ISOCAM、EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-BUNGARD-GUI（不包括其最新的安全改动）、EH3D-SUITE-LAUNCHER、EH3D-STUDIO 以及 PHOENIX 各程序（PCB、PNP、CAD、CNC、LASER 和 3DP）；其他程序的窗口没有在屏幕上看过。看到窗口并不能说明任何硬件情况：没有使用任何机器、相机或打印机。请预期会有粗糙之处。语言有英语、西班牙语、德语、法语、意大利语、日语、中文和欧洲葡萄牙语。中文和日语需要系统装有 CJK 字体。

## 6. 用模拟机器试用服务器

按 [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_zho.md) 操作：连接方式为 `demo` 的机器是模拟器。

## 在连接真实机器之前

请阅读 [NODES_AND_SAFETY.md](NODES_AND_SAFETY_zho.md)。然后让机器的急停触手可及、主轴不装刀具、台面上不放工件，再开始。
