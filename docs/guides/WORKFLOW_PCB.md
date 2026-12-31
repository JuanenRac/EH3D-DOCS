# From a board to the machine files

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

The steps below chain the programs of the suite. Each command comes from the program's own documentation, but **the whole chain has never been run from end to end, nothing made this way has been milled, drilled, cut or assembled, and no other tool has opened the Gerber and drill files of PHOENIX-PCB.** Check every file before the next step. Replace names in capitals with your own.

A worked example with a small board is in the [tutorial from a PCB to the Bungard programs](../tutorials/TUTORIAL_PCB_TO_BUNGARD.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. The board

EH3D-PHOENIX-PCB (`phoenix`) has its own editor, reads EAGLE and KiCad designs (prototype readers) and checks a board. Its tutorials, in the eight languages, are in `docs/tutorials/` of that repository; start with [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). Boards from another design tool can skip to step 3 with the Gerber and Excellon files that tool writes.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` writes one Gerber X2 file for each layer (`NN_<layer>.gbr`), `drill_pth.drl` and `drill_npth.drl`, `placement.csv`, `bom.csv` and `manifest.json` with the SHA-256 of each file. It reads the files back before writing and never replaces a file that exists. Details: `docs/EXPORT.md` of that repository.

## 2. Look before you cut

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Look at the picture: size in millimetres, holes inside the copper, layers over each other, mirrored sides.

## 3. Isolation of the copper (EH3D-ISOCAM)

**One origin for every file.** ISOCAM moves a plot (`.plt`) so that no coordinate is negative and leaves the drill file where it is, and a board from KiCad usually has negative Y: the outline would be cut away from the holes. Give the same `--offset-x-mm` and `--offset-y-mm` to `isolate`, `drills` (step 4) and `route` (step 5), large enough to make every coordinate positive, and add `--hpgl-shift-negative no` to every plot. The [tutorial](../tutorials/TUTORIAL_PCB_TO_BUNGARD.md) works out the numbers for its board.

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

The output is G-code for `.nc`, HP-GL for `.plt` and DXF for `.dxf`. The tool diameters, depth, feed and the mirroring of the bottom side are settings: `eh3d-isocam config` prints every one with its default, and `--config FILE` or an option of the same name changes it. ISOCAM does not clear the copper between the paths unless you ask for it (`rubout-area`).

## 4. Drilling (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan` (like `routepro-plan` below) is not in the release packages: run it from a copy of the source with `cargo run --release --bin drillpro-plan -- holes.ncd`. It works out the job on paper with the same holes, tools and machine file that a start uses (`--data DIR` is the folder with the tool table and the configuration), and reports how far each axis goes. A drill file that does not say how its numbers are written is refused until you choose (`--drill-format`). Compare the number of holes and the size of the box with the board. Then open the file in `drillpro`; with no machine file it runs on the simulator.

## 5. Routing the outline (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO reads HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR`; other commands are counted and ignored). The depth, passes and feeds of each pen are in its tool table. `eh3d-isocam route` has already moved the outline outwards by the radius of the cutter (`route_tool_mm`, 1 mm by default), so with its plot leave `cutter_mm` out of the machine file: ROUTEPRO would move the path a second time and the board would come out larger. `cutter_mm` is only for an outline drawn at its real size. EH3D-BUNGARD-GUI opens drilling and HP-GL files, and Gerber and DXF outlines, and runs both kinds of job.

## 6. A table that is not flat

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` corrects Z with a height map and refuses arcs unless `--arcs cut` is given. The maps made so far come from a simulated probe (`eh3d-autolevel demo-map`); no real table has been measured.

## 7. Solder paste stencil (EH3D-STENCILCAM)

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` reports openings that would not release the paste. The output is G-code for a laser or HP-GL for a plotter. The kerf of your laser has to be measured and given (`--kerf`). No stencil has been cut.

## 8. Placing the parts (EH3D-PHOENIX-PNP)

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

It reads position files of KiCad and CSV tables; run `parts` first and check that it understood yours, including the rotation of bottom-side parts. You write the table of feeders (the repository has examples). Everything runs on a simulated machine: the program drives no machine and has no camera.

## The same work inside one project

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` and `eh3d-stencilcam project convert FILE.eh3d` work on the job inside an `.eh3d` project, keep their results in their own branch and tell when the job has changed since ([PROJECT_FILE.md](../PROJECT_FILE.md)).
