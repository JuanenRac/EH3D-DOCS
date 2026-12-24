# 教程：从电路板到 Bungard 程序

把一块小电路板（30 mm × 20 mm，两个电阻，一个过孔）从设计文件做到 EH3D-DRILLPRO 和 EH3D-ROUTEPRO 可载入的文件：钻孔、隔离路径和外形。

*本译文未经母语者审校。*

**已验证的内容：**下面的每条命令都用已发布的 Windows 安装包运行过（PHOENIX-PCB 0.3.0、GERBERVIEWER 0.1.6、ISOCAM 0.2.7、DRILLPRO 0.3.1、ROUTEPRO 0.2.8），三个文件也在没有机器的情况下载入了两个 Bungard 程序。**没有钻孔、铣削或切割任何东西。**本套件从未在 Bungard 机器上完成过一个完整作业。

## 开始之前

* 下载安装包并校验：[INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_zho.md)（英文）。在解压目录中运行程序，或给出完整路径。在 Windows PowerShell 中，当前目录下的程序写作 `.\name`。
* 示例电路板是 EH3D-PHOENIX-PCB 仓库中的 `examples/tutorials/kicad/demo.kicad_pcb`，规则文件是 `examples/tutorials/rules_relaxed.json`。两者都不在发布包里，请从仓库获取。下面的命令假定它们在工作目录中。

## 1. 检查电路板并输出制造文件

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` 输出 `Confirmed: 0` 和 `Inconclusive: 0`。`export` 在新目录 `fab` 中写出十个文件，包括 `02_f_cu.gbr`（顶层铜）、`06_edge_cuts.gbr`（外形）、`drill_pth.drl`（金属化孔）和 `manifest.json`。

## 2. 加工前先查看

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` 报告孔位于铜皮内（只有一层铜，没有可对位的内容）。不要把外形放进 `check`：它比较各层的中心，铜皮不在板子正中时会判为失败。用浏览器打开 `view.svg`，查看尺寸、孔位和镜像面。

## 3. 所有文件使用同一原点

导出的电路板 Y 坐标为负（0 到 -20）。把 ISOCAM 的每个输出移动相同的量，使坐标全部为正并共用原点：

```text
--offset-x-mm 5 --offset-y-mm 25
```

电路板于是位于 X 5 到 35 mm、Y 5 到 25 mm。绘图文件（`.plt`）还要加上 `--hpgl-shift-negative no`。**不加的话 ISOCAM 会自行平移绘图，与钻孔文件不再对齐。**

## 4. 隔离路径

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` 回答 `the tool fits between every piece of copper`。结果是给 ROUTEPRO 的 HP-GL 文件：8 条路径，第一遍用笔 `SP1`，第二遍用 `SP2`。刀具为 0.2 mm（`fine_tool_mm`）；`eh3d-isocam config` 列出所有设置及默认值。底层需要镜像（设置项 `mirror`）；本例只有顶层。用于 G 代码机器时改为输出 `iso.nc`，并用 `eh3d-isocam simulate iso.nc` 检查。

## 5. 钻孔与外形

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` 含 3 个孔：`T1`（0.3 mm，过孔）和 `T2`（0.8 mm，两个焊盘）。`outline.plt` 是一条路径，已按 1 mm 铣刀（`route_tool_mm`）的半径向外偏移。因此不要在 ROUTEPRO 的机器文件中设置 `cutter_mm`，否则会偏移两次。

## 6. 钻孔：EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang zh
```

没有机器文件时，作业在内置模拟器上运行。主界面显示 `总数 00003`、文件名、X 15.01 到 24.99 mm、Y 13.00 到 15.01 mm。按每个标签中高亮的字母即按下对应按钮。加工真实电路板之前：

* **偏移**（两个输入框，以及通过移动机头来设定它们的 **原点** 按钮）：文件原点在台面上的位置。安装包初始值为 2.50 mm。
* **板厚**（Z 下方）：电路板厚度。初始值 1.00；常见板子填 1.60。**垫板** 是下面的牺牲板。
* **刀具**：刀具表。第 `01` 行对应文件中的 `T1`，第 `02` 行对应 `T2`；编号不是直径。安装包中这两行的 **行程**（钻尖超出电路板的量）都是 0.0：按你的钻头设置，并检查 **进给** 和 **主轴**。
* **配置**：范围限制应为台面的实际尺寸。
* **开始**：程序询问 `确定启动主轴吗？`（**注意！**），随后每把刀具显示一次 **换刀**。按 `Esc` 打开 **已中断 / 下一步？**，可选 **继续** 或 **取消**。

**载入** 按钮可打开其他文件。`drillpro-console` 在终端中绘制同样的界面。

## 7. 隔离与外形：EH3D-ROUTEPRO

ROUTEPRO 从刀具表中取每支笔的深度：笔 `SP1` 使用第 `01` 行。**安装包刀具表中第 01、02 行分两遍切深 1.8 mm：用这张表做隔离会把板子锯开。**请为隔离单独建一个目录，放入 `ROUTEPRO.RTD` 和 `ROUTEPRO.RCF` 的副本：

1. 把两个文件复制到新目录 `iso-tools`。
2. 在 `iso-tools/ROUTEPRO.RTD` 中把第 `01`、`02` 行改为 `0.1 01 0500 0200 60000`（深度、遍数、进给、下刀进给、主轴），保留行首编号。这些只是在废料上试验的起始值，不是经过验证的参数。

```bash
routepro iso.plt --data iso-tools --lang zh
routepro outline.plt --lang zh
```

第一个界面显示 `总数 00008`，第二个显示 `总数 00001`，X 4.50 到 35.50 mm、Y 4.50 到 25.50 mm：即按铣刀半径放大的板子。把 **偏移** 和 **板厚** 设成与 DRILLPRO 相同，检查 **刀具**，然后按 **开始**。外形使用常规刀具表的第 `01` 行（1.8 mm，两遍）。

在机器上合理的顺序是钻孔、隔离、外形，期间不要移动电路板。

## 使用真实机器之前

程序默认在模拟器上运行。真实机器在 `machine.cfg` 文件中选择（复制 `machine.cfg.example`），此后 **按开始机器就会运动**。请阅读安装包中的 `GUIDE_zho.txt` 和 [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_zho.md)。先在主轴不装刀具、手放在电源开关旁的情况下试运行：这些程序不是安全系统。串口协议曾驱动过一台 Bungard CCD MTC 的各轴；但没有在其上运行过任何钻孔或铣削作业。
