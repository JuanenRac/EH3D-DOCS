# 从电路板到机器文件

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*本译文未经母语者审校。*

以下步骤把本套件的程序串联起来。每条命令都来自该程序自身的文档，但**整条链路从未从头到尾运行过，用这种方式生成的任何东西都没有被铣削、钻孔、切割或装配过，也没有其他工具打开过 PHOENIX-PCB 的 Gerber 和钻孔文件。** 进入下一步之前请检查每个文件。把大写名称换成你自己的。

用一块小电路板完成的示例见[从 PCB 到 Bungard 程序的教程](../tutorials/TUTORIAL_PCB_TO_BUNGARD_zho.md)。

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. 电路板

EH3D-PHOENIX-PCB（`phoenix`）有自己的编辑器，可读取 EAGLE 和 KiCad 设计（原型读取器）并检查电路板。它的教程有八种语言，位于该仓库的 `docs/tutorials/`；请从 [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md) 开始。来自其他设计工具的电路板，可用该工具写出的 Gerber 和 Excellon 文件直接进入第 3 步。

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` 为每一层写一个 Gerber X2 文件（`NN_<layer>.gbr`），以及 `drill_pth.drl` 和 `drill_npth.drl`、`placement.csv`、`bom.csv` 和记录每个文件 SHA-256 的 `manifest.json`。写入前它会回读文件，并且从不覆盖已存在的文件。详见该仓库的 `docs/EXPORT.md`。

## 2. 切削之前先查看

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

查看图片：以毫米计的尺寸、孔是否在铜内、各层是否重合、是否有镜像面。

## 3. 铜层隔离（EH3D-ISOCAM）

**所有文件使用同一个原点。** ISOCAM 会移动绘图文件（`.plt`），使坐标不为负，而钻孔文件保持原位；KiCad 的电路板通常 Y 为负值，这样外形就会相对于孔错位切割。给 `isolate`、`drills`（第 4 步）和 `route`（第 5 步）指定相同的 `--offset-x-mm` 和 `--offset-y-mm`，数值要大到使所有坐标为正，并给每个绘图文件加上 `--hpgl-shift-negative no`。[教程](../tutorials/TUTORIAL_PCB_TO_BUNGARD_zho.md)中算出了示例电路板的数值。

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

`.nc` 输出 G 代码，`.plt` 输出 HP-GL，`.dxf` 输出 DXF。刀具直径、深度、进给和底层镜像都是设置项：`eh3d-isocam config` 打印每一项及其默认值，`--config FILE` 或同名选项可修改。除非你要求（`rubout-area`），ISOCAM 不会清除路径之间的铜。

## 4. 钻孔（EH3D-DRILLPRO，Bungard CCD）

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan`（下面的 `routepro-plan` 同样）不在发行包中：请在源码副本中用 `cargo run --release --bin drillpro-plan -- holes.ncd` 运行。它用与实际启动相同的孔、刀具和机器文件在纸面上推算作业（`--data DIR` 是含刀具表和配置的文件夹），并报告各轴移动多远。没有说明数字写法的钻孔文件会被拒绝，直到你做出选择（`--drill-format`）。将孔数和外框尺寸与电路板比较。然后在 `drillpro` 中打开文件；没有机器文件时它在模拟器上运行。

## 5. 铣外形（EH3D-ROUTEPRO）

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO 读取 HP-GL（`IN`、`SP`、`PU`、`PD`、`PA`、`PR`；其他命令计数后忽略）。每支笔的深度、遍数和进给在其刀具表中。`eh3d-isocam route` 已经把外形按刀具半径（`route_tool_mm`，默认 1 mm）向外偏移了，因此使用它生成的绘图文件时，不要在机器文件中写 `cutter_mm`：否则 ROUTEPRO 会把路径再偏移一次，做出的电路板会偏大。`cutter_mm` 只用于按实际尺寸绘制的外形。EH3D-BUNGARD-GUI 可打开钻孔和 HP-GL 文件以及 Gerber 和 DXF 外形，并运行两类作业。

## 6. 不平的台面

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` 用高度图修正 Z，除非给出 `--arcs cut`，否则拒绝圆弧。迄今生成的高度图来自模拟探头（`eh3d-autolevel demo-map`）；没有测量过任何真实台面。

## 7. 锡膏钢网（EH3D-STENCILCAM）

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` 报告无法脱膏的开口。输出为激光用的 G 代码或绘图机用的 HP-GL。激光的切缝宽度（kerf）需要实测后给出（`--kerf`）。没有切割过任何钢网。

## 8. 贴装元件（EH3D-PHOENIX-PNP）

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

它读取 KiCad 的位置文件和 CSV 表格；请先运行 `parts`，确认它正确理解了你的文件，包括底层元件的旋转。供料器表由你编写（仓库中有示例）。一切都在模拟机器上运行：该程序不驱动任何机器，也没有相机。

## 在一个项目内完成同样的工作

`eh3d-isocam project isolate FILE.eh3d`、`drillpro-plan project plan FILE.eh3d`、`routepro-plan project ...` 和 `eh3d-stencilcam project convert FILE.eh3d` 处理 `.eh3d` 项目内的作业，把结果保存在各自的分支，并在作业此后发生变化时提示（[PROJECT_FILE.md](../PROJECT_FILE.md)）。
