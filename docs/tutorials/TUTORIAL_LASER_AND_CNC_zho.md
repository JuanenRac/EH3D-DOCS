# 教程：用激光和 CNC 加工一块板

把同一块小板（带一个孔和一个面板区域）分别用 EH3D-PHOENIX-LASER 做激光程序、用 EH3D-PHOENIX-CNC 做 CNC 程序，并在任何东西运动之前检查每个程序。

*本译文未经母语者审校。*

**已验证的内容：**下面的每条命令都用已发布的 Windows 安装包在文件和模拟器上运行过（PHOENIX-LASER 0.2.4、PHOENIX-CNC 0.3.3、CAM-DEBUGGER 0.1.5）。**没有烧蚀或铣削任何东西，也没有连接任何真实控制器**，激光模式 `$32=1` 同样如此。

## 开始之前

下载安装包并校验：[INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_zho.md)（英文）。激光安装包自带本文使用的 `examples` 目录（`plate.svg`、`plate.dxf`、`plate.cfg`、`safety.cfg`）；CNC 部分也使用其中的 `plate.dxf`。在包含 `examples` 的目录中运行命令，程序放在 `PATH` 中或写完整路径。

激光需要封闭罩、对应波长的护目镜、抽风和专人看守。CNC 需要防护装置、急停和夹紧的工件。本套件的任何软件都不是安全系统。

## 第一部分：激光

### 1. 控制器的激光模式

GRBL 控制器必须处于激光模式 `$32=1`，且 `$30` 必须等于程序的满功率值（`plate.cfg` 中为 1000）。`$32=0` 时，机头静止时光束可能仍然开着。把控制器对 `$$` 的回复存成文本文件并检查（不会向机器发送任何内容）：

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

`$32=0` 时以 `1` 结束，并指出激光模式未开启。请用你自己的发送软件设置 `$32=1`；`phoenix-laser grbl laser-mode on` 只能用于带网络接口的控制器（`--address HOST:PORT --confirm-write --confirm-dangerous`），且只在模拟器（`--simulator`）上试过。

### 2. 在废料上打测试方块

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

生成 12 个方块，功率 20 到 80 % 对应速度 1000 到 3000 mm/min。在你的材料废料上烧蚀，把选定的功率和速度写进 `.cfg` 文件的图层。

### 3. 生成程序

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` 说明每种颜色做什么：这里红色以 90 %、300 mm/min 分两遍切割，蓝色以 25 % 雕刻。`verify` 以 `verdict: pass` 结束。

为什么要 `--origin 40,40`：不加时，割缝补偿会把切割线移到 -0.1 mm，超出工作台；而且 `safety.cfg` 禁止在 0 到 25 mm 的夹具区内烧蚀，此时 `verify` 给出 `verdict: FAIL` 和原因。请在设置文件中填写你自己的台面（`bed_x_mm`、`bed_y_mm`）和区域。

`plate.cfg` 在每遍切割时把 Z 降低 0.1 mm（`focus_step = -0.1`）。如果你的机器没有软件控制的 Z 轴，请删除该行。

### 4. 先走框，再烧蚀

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang zh
```

`frame.nc` 在激光关闭的状态下沿作业矩形走一圈（位于 39.9, 39.9 的 38.2 × 23.2 mm）。先运行它，看机头走到哪里。`checklist` 打印首次运行的步骤，供人员逐项勾选。然后用你控制器所用的软件发送 `plate.nc`。

## 第二部分：CNC

### 5. 由图纸生成程序

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` 读取 3 条路径并沿其生成切削，深 1 mm，分两层每层 0.5 mm（运动设置中的 `import_depth`、`import_pass`、`import_feed`）。刀具中心走在线上：不做刀具半径补偿。`--report` 以 `1` 结束，并警告**主轴停止时**在切削、程序没有结束指令。

### 6. 加上主轴和结束指令

用文本编辑器打开 `part.nc`。在开头加两行：

```text
M3 S10000
G4 P2
```

在结尾加两行：

```text
M5
M30
```

另存为 `part-run.nc`。主轴转速按你的刀具和材料选取。

### 7. 检查

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

报告显示 `Nothing looks wrong`，`eh3d-camdebug` 显示 `no findings`：38 × 23 mm，Z 从 -1 到 5 mm。每个压板加一个 `--clamp X0,Y0,X1,Y1,高度`。这些检查只读取文件，并不了解你的毛坯和刀具。

### 8. 在模拟机器上试运行

```bash
phoenix-cnc part-run.nc
```

不指定端口时，窗口驱动的是**模拟**机器。按 **开始**；**暂停**、**继续** 和 **停止程序** 控制运行。真实的 GRBL 控制器用 `--grbl PORT` 选择（需带串口支持的版本），并且还需要 `--start-real` 与 `--start` 一起使用。所有控制器方言都只在模拟器上试过。第一次真实切削之前：在刀具不接触工件的情况下设定零点（**XYZ 置零**），在毛坯上方空走一遍，手放在急停上。

## 在 CAM-DEBUGGER 中查看激光程序

`eh3d-camdebug check plate.nc --laser --table 300,200` 也能读取激光程序。由于 `focus_step` 的 Z 轴步进，它会报告低于表面的快速移动（Z = 0 被视为材料上表面）：这来自对焦步进，请结合你的 Z 零点判断。
