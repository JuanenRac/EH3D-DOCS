# 教程：从 CAD 零件到 3D 打印文件

用 EH3D-PHOENIX-CAD 做一个电子设备外壳，把它分成托盘和平盖，再用 EH3D-PHOENIX-3DP 把两者切片成 G 代码。

*本译文未经母语者审校。*

**已验证的内容：**下面的每条命令都用已发布的 Windows 安装包运行过（PHOENIX-CAD 0.2.2、PHOENIX-3DP 0.1.9）。**没有打印任何东西**，任何打印机配置都未在打印机上试过，也没有其他 CAD 或切片软件打开过这些文件。

## 开始之前

下载两个安装包并校验：[INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_zho.md)（英文）。在各自目录中运行程序或给出完整路径（Windows PowerShell 中写作 `.\name`）。所有命令都支持 `--lang en|es|de|fr|it|ja|zh|pt`；这里使用 `en`，以便引用的信息完全一致。

## 1. 新建项目

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

模板有 `box`、`plate`、`frame`、`assembly`。外壳外部尺寸 104 × 64 × 35 mm，内部 100 × 60 × 30 mm，带 USB 开口、通风孔、圆角、四个立柱和盖子。`check` 把每个步骤列为 `valid`，并以电路板周围的余量报告 `It fits`。

## 2. 修改尺寸

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` 和 `width` 是内部尺寸（毫米）。换成你的数值后再运行 `check`。本教程保持 100 和 60。

## 3. 去掉盖子步骤

启用盖子时，导出的 STL 是**一个封闭实体**：盖子与盒体连在一起。要打印开口的托盘，请保存一个关闭盖子的变体并应用它：

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` 会以抑制 `lid` 步骤的状态保存项目。

## 4. 导出并一分为二

顶壁从 Z = 32 mm 开始（底 2 mm 加内部 30 mm）。导出 STL 并在此处切开：

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` 为 104 × 64 × 32 mm，`lid-flat.stl` 为 104 × 64 × 3 mm；两者都以 `Printable: closed, wound the same way everywhere and holds volume` 结束。**这样得到的盖子只是一块平板：没有螺丝孔，也没有定位唇边。**已存在的文件不会被覆盖，除非加 `--overwrite`。

在窗口中（`eh3d-phoenix-cad box.phoenixproj`），同样的导出在 **导出** 菜单里。

## 5. 选择打印机并检查是否放得下

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

打印机用列表中的名称指定，请换成你的机型。`printers` 会标出未经验证的配置。

## 6. 切片

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

工艺有 `draft`、`standard`、`fine`、`strong`；`--set "key=value;key=value"` 修改单项设置，`--filament ID` 从列表中选耗材。本例中托盘 160 层、预计约 3 小时，盖子 15 层、约 1 小时。时间只是估计值。超出配置上限的温度或速度会被拒绝，绝不会自动调低；`check-profile` 会说明哪些上限因厂家未给出而无法检查。

## 打印之前

用查看器打开 G 代码查看前几层，核对开头指令是否适合你的打印机（`G28`、温度），首次尝试时不要离开。这些零件尚未打印过：请在第一次打印后测量电路板和盖子的配合。
