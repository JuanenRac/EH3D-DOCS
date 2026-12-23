# Tutorial: from a CAD part to a 3D print file

You make an electronics enclosure with EH3D-PHOENIX-CAD, split it into a tray and a flat lid, and turn both into G-code with EH3D-PHOENIX-3DP.

**What has been checked:** every command below was run with the published Windows packages (PHOENIX-CAD 0.2.2, PHOENIX-3DP 0.1.9). **Nothing was printed**, no printer profile has been tried on a printer, and no other CAD program or slicer has opened the files.

## Before you start

Download the two packages and check them: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY.md). Run each program from its folder or give its full path (on Windows PowerShell, `.\name`). Every command accepts `--lang en|es|de|fr|it|ja|zh|pt`.

## 1. Make a project

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

The templates are `box`, `plate`, `frame` and `assembly`. The box is 104 x 64 x 35 mm outside and 100 x 60 x 30 mm inside, with a USB port, a vent, rounded corners, four posts and a lid. `check` lists every step as `valid` and says `It fits` with the room left around the board.

## 2. Change a size

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` and `width` are the inner size in millimetres. Change them to your own and run `check` again. The tutorial keeps 100 and 60.

## 3. Take the lid step out

With the lid on, the exported STL is **one closed body**: the lid is joined to the box. To print the tray open, keep a variant with the lid switched off and apply it:

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` saves the project with the step `lid` suppressed.

## 4. Export and cut in two

The top wall of the box begins at Z = 32 mm (2 mm of floor and 30 mm inside). Export the STL and cut it there:

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` is 104 x 64 x 32 mm and `lid-flat.stl` 104 x 64 x 3 mm; both end with `Printable: closed, wound the same way everywhere and holds volume`. **The lid made this way is a plain plate: it has no screw holes and no centring lip.** A file that already exists is not written over unless you add `--overwrite`.

In the window (`eh3d-phoenix-cad box.phoenixproj`) the same export is in the **Export** menu.

## 5. Choose a printer and check the fit

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

The printer is a name of the list; use yours. `printers` marks the profiles that have not been verified.

## 6. Slice

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

The processes are `draft`, `standard`, `fine` and `strong`; `--set "key=value;key=value"` changes single settings and `--filament ID` picks one of the list. In this example the tray has 160 layers and about 3 h of estimated time, the lid 15 layers and about 1 h. The time is an estimate. A temperature or speed over the limit of the profile is refused, never lowered; `check-profile` says which limits it could not check because the maker states none.

## Before you print

Open the G-code in a viewer and look at the first layers, check the start lines against your printer (`G28`, temperatures), and stay with the printer on the first try. The parts have not been printed: measure the fit of your board and of the lid on a first print.
