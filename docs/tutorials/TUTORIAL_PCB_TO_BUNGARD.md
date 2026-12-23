# Tutorial: from a PCB to the Bungard programs

You take a small board (30 mm by 20 mm, two resistors, one via) from the design file to the files that EH3D-DRILLPRO and EH3D-ROUTEPRO load: drill holes, isolation paths and the outline.

**What has been checked:** every command below was run with the published Windows packages (PHOENIX-PCB 0.3.0, GERBERVIEWER 0.1.6, ISOCAM 0.2.7, DRILLPRO 0.3.1, ROUTEPRO 0.2.8), and the three files were loaded in the two Bungard programs without a machine. **Nothing was drilled, milled or cut.** No whole job of the suite has run on a Bungard machine.

## Before you start

* Download the packages and check them: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY.md). Run each program from the folder where you unpacked it, or give its full path. On Windows PowerShell a program in the current folder is written `.\name`.
* The example board is `examples/tutorials/kicad/demo.kicad_pcb` of the EH3D-PHOENIX-PCB repository, with the rule file `examples/tutorials/rules_relaxed.json`. Neither is inside the release package: take them from the repository. The commands below assume they are in the folder where you work.

## 1. Check the board and write the manufacturing files

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` prints `Confirmed: 0` and `Inconclusive: 0`. `export` writes ten files in the new folder `fab`, among them `02_f_cu.gbr` (the top copper), `06_edge_cuts.gbr` (the outline), `drill_pth.drl` (the plated holes) and `manifest.json`.

## 2. Look before you cut

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` says that the holes are inside the copper (with a single copper layer there is nothing to line up). Leave the outline out of `check`: it compares the centres of the layers, and copper that is not in the middle of the board makes it fail. Open `view.svg` in a web browser and look at size, holes and mirrored sides.

## 3. One origin for every file

The exported board has negative Y coordinates (from 0 down to -20). Move every output of ISOCAM by the same amount, so that all of them are positive and share the origin:

```text
--offset-x-mm 5 --offset-y-mm 25
```

The board then lies from X 5 to 35 mm and from Y 5 to 25 mm. For a plot (`.plt`) add `--hpgl-shift-negative no` as well. **Without it ISOCAM moves the plot by its own amount and it no longer matches the drill file.**

## 4. Isolation paths

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` answers `the tool fits between every piece of copper`. The result is an HP-GL file for ROUTEPRO: 8 paths, pen `SP1` for the first pass and `SP2` for the second. The tool is 0.2 mm (`fine_tool_mm`); `eh3d-isocam config` lists every setting with its default. A bottom layer has to be mirrored (setting `mirror`); this example has only a top layer. For a G-code machine write `iso.nc` instead and check it with `eh3d-isocam simulate iso.nc`.

## 5. Holes and outline

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` holds 3 holes: `T1` (0.3 mm, the via) and `T2` (0.8 mm, two pads). `outline.plt` is one path, already moved outwards by the radius of a 1 mm cutter (`route_tool_mm`). So do not set `cutter_mm` in the machine file of ROUTEPRO: the path would be moved twice.

## 6. Drilling: EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang en
```

With no machine file the job runs on the built-in simulator. The main screen shows `Total 00003`, the file name, and X from 15.01 to 24.99 and Y from 13.00 to 15.01 mm. The highlighted letter of each label presses its button. Before a real board:

* **Offset** (two fields, and the button **Offset** to set them by moving the head): where the origin of your files is on the table. The package starts with 2.50 mm.
* **Board** (under Z): the thickness of the board. The package starts with 1.00; write 1.60 for a usual board. **Base** is the sacrificial plate under it.
* **Tools**: the table of tools. Line `01` is `T1` of the file and line `02` is `T2`; the numbers are not diameters. In the package both lines have a **Stroke** (how far the tip goes past the board) of 0.0: set what your drills need, and check **Feed** and **Spindle**.
* **Config.**: the clipping is the real size of your table.
* **Start**: the program asks `OK to start the spindle?` (**Attention!**) and then shows **Tool Change** for every tool. `Esc` opens **INTERRUPTED / What next?** with **Cont.** and **Abort**.

The button **Load** opens another file. `drillpro-console` draws the same screens in a terminal.

## 7. Isolation and outline: EH3D-ROUTEPRO

ROUTEPRO takes the depth of each pen from its table: pen `SP1` cuts with line `01`. **In the table of the package lines 01 and 02 cut 1.8 mm deep in two passes: with that table the isolation would saw the board apart.** Make a folder with its own copy of `ROUTEPRO.RTD` and `ROUTEPRO.RCF` for the isolation:

1. Copy both files into a new folder `iso-tools`.
2. In `iso-tools/ROUTEPRO.RTD` change lines `01` and `02` to `0.1 01 0500 0200 60000` (depth, passes, feed, plunge feed, spindle) and keep the number at the start of each line. These values are a starting point for a test on scrap, not a tested recipe.

```bash
routepro iso.plt --data iso-tools --lang en
routepro outline.plt --lang en
```

The first screen shows `Total 00008`, the second `Total 00001` with X from 4.50 to 35.50 and Y from 4.50 to 25.50 mm: the board grown by the radius of the cutter. Set **Offset** and **Board** to the same values as in DRILLPRO, check **Tools**, and press **Start**. The outline uses line `01` of the normal table (1.8 mm, two passes).

A sensible order at the machine is holes, isolation, outline, without moving the board in between.

## Before a real machine

The programs start on a simulator. A real machine is chosen in the file `machine.cfg` (copy `machine.cfg.example`), and from then on **Start moves the machine**. Read the `GUIDE_eng.txt` of the package and [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY.md). Try first with no tool in the spindle and your hand near the power switch: the programs are not a safety system. The serial protocol has moved the axes of one Bungard CCD MTC; no routing or drilling job has been run on it.
