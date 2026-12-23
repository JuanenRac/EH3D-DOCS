# Tutorial: a plate on the laser and on the CNC

You prepare the same small plate (with a hole and a panel) for a laser with EH3D-PHOENIX-LASER, and for a CNC with EH3D-PHOENIX-CNC, checking each program before anything moves.

**What has been checked:** every command below was run with the published Windows packages (PHOENIX-LASER 0.2.4, PHOENIX-CNC 0.3.3, CAM-DEBUGGER 0.1.5) on files and simulators. **Nothing was burnt or milled, and no real controller was connected**, including the laser mode `$32=1`.

## Before you start

Download the packages and check them: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY.md). The laser package brings the folder `examples` used here (`plate.svg`, `plate.dxf`, `plate.cfg`, `safety.cfg`); the CNC part uses `plate.dxf` from it too. Run the commands from the folder that holds `examples`, with the programs on the `PATH` or written with their full path.

A laser needs an enclosure, goggles for its wavelength, extraction and a person watching. A CNC needs its guards, its emergency stop and the work held down. No software of the suite is a safety system.

## Part 1: laser

### 1. Laser mode of the controller

A GRBL controller must be in laser mode, `$32=1`, and `$30` must be the full power of the program (1000 in `plate.cfg`). With `$32=0` the beam can stay on while the head stands. Save the answer of the controller to `$$` in a text file and check it (nothing is sent to the machine):

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

With `$32=0` it ends with `1` and says that the laser mode is off. Set `$32=1` with your own sender; `phoenix-laser grbl laser-mode on` can do it only on a controller with a network port (`--address HOST:PORT --confirm-write --confirm-dangerous`), and was tried only against a simulator (`--simulator`).

### 2. Test squares on scrap

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

It writes 12 squares, powers 20 to 80 % against 1000 to 3000 mm/min. Burn them on a scrap of your material and write the power and speed you choose in the layers of the `.cfg` file.

### 3. Make the program

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` says what each colour does: here red is cut at 90 % and 300 mm/min in two passes, blue is engraved at 25 %. `verify` ends with `verdict: pass`.

Why `--origin 40,40`: without it the kerf moves the cut to -0.1 mm, outside the bed, and `safety.cfg` also forbids burning in a clamp zone from 0 to 25 mm; `verify` then says `verdict: FAIL` and the reasons. Put your own bed (`bed_x_mm`, `bed_y_mm`) and zones in the settings file.

`plate.cfg` lowers Z by 0.1 mm at each cutting pass (`focus_step = -0.1`). Remove that line if your machine has no Z axis under software control.

### 4. Frame, then burn

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang en
```

`frame.nc` traces the rectangle of the work with the laser off (38.2 x 23.2 mm at 39.9, 39.9). Run it first and see where the head goes. `checklist` prints the steps of a first run for a person to tick off. Then send `plate.nc` with the program that you use for your controller.

## Part 2: CNC

### 5. A program from the drawing

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` reads 3 paths and writes cuts along them, 1 mm deep in two passes of 0.5 mm (`import_depth`, `import_pass`, `import_feed` in the motion settings). The line goes on the path itself: the radius of the cutter is not compensated. `--report` ends with `1` and warns that the cutting runs **with the spindle off** and that the program has no end.

### 6. Add the spindle and the end

Open `part.nc` in a text editor. Put these two lines at the top:

```text
M3 S10000
G4 P2
```

and these two at the end:

```text
M5
M30
```

Save it as `part-run.nc`. Use the spindle speed of your tool and material.

### 7. Check it

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

The report says `Nothing looks wrong` and `eh3d-camdebug` says `no findings`: 38 x 23 mm, Z from -1 to 5 mm. Add `--clamp X0,Y0,X1,Y1,HEIGHT` for each clamp. These checks read the file; they do not know your stock or your tool.

### 8. Try it on the simulated machine

```bash
phoenix-cnc part-run.nc
```

The window drives a **simulated** machine unless you give it a port. Press **Start**; **Pause**, **Resume** and **Stop program** act on the run. A real GRBL controller is chosen with `--grbl PORT` (in a build with serial support) and also needs `--start-real` together with `--start`. All the controller dialects were tried against simulators only. Before the first real cut: set the zero with no tool touching the work (**Zero XYZ**), run once above the stock, and keep a hand on the emergency stop.

## The laser program in CAM-DEBUGGER

`eh3d-camdebug check plate.nc --laser --table 300,200` also reads a laser program. With the Z steps of `focus_step` it reports rapid moves below the surface (Z = 0 is taken as the top of the material): that comes from the focus steps, so judge it knowing your Z zero.
