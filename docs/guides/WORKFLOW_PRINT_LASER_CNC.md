# 3D printing, laser and CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

**Nothing on this page has run on a real printer, laser or CNC, and a person has seen the windows of the PHOENIX programs on screen, working well, without checking them item by item.** A file that passes a check of the program is not a file that is safe for your machine.

Worked examples: [from a CAD part to a 3D print file](../tutorials/TUTORIAL_CAD_TO_3DP.md) and [a plate on the laser and on the CNC](../tutorials/TUTORIAL_LASER_AND_CNC.md).

## 3D printing (EH3D-PHOENIX-3DP, `phoenix-3dp`)

It reads STL, OBJ and 3MF, slices with a small slicer of its own and writes G-code for Marlin, Klipper, RepRapFirmware and Bambu dialects. The printer profiles come from public data and none was tried on a printer.

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

A temperature or speed over what the profile allows is refused, not cut down. `--process draft|standard|fine|strong` chooses a starting process and `--set "key=value;key=value"` changes settings. The links to printers (Moonraker, OctoPrint, Bambu) were tried only against simulators, and the direct link to a Bambu printer has every order switched off by default. The server can also watch printers **read only** ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS.md)).

## Laser (EH3D-PHOENIX-LASER, `phoenix-laser`)

It engraves pictures and cuts or fills SVG, DXF and LBRN2 drawings.

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

Set the power, speed, passes and beam width of each layer in the settings file (`docs/vector-settings.md` of that repository); `verify` checks the program against the limits you give it. Make the calibration grid on a scrap piece first. A laser needs an enclosure, the right goggles, ventilation that suits the material and a person watching; some materials give off poisonous fumes and must not be cut. No software of the suite knows what is under the beam.

## CNC (EH3D-PHOENIX-CNC, `phoenix-cnc`)

The window drives a **simulated** machine by default: position, jog, zero, homing, a G-code program with pause and stop and its path drawn on the table.

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

The simulated machine takes straight moves only: arcs, canned cycles and probing are checked and timed on paper, and a program with them stops at that line on the simulator. A serial port is opened only for GRBL, grblHAL or Marlin; all of them were tried against simulators only. The emergency stop of the window is not a safety circuit.

### Check a program first (EH3D-CAM-DEBUGGER)

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

It reports the time (an upper bound), rapid moves into the material, moves off the table, cuts with the spindle off and heads over clamps. It ends with 1 on an alert and 3 when there are only warnings.

## Where the drawings come from

EH3D-PHOENIX-CAD (`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`) makes enclosures and parts; no other CAD program has opened its files and nothing was printed or machined from them. See `docs/EXPORT.md` of that repository.
