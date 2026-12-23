# Overview: which program does what, and how they connect

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

EH3D is a set of separate programs for a small workshop. Each one is useful alone; they exchange **files**, and the programs that drive machines can also send their work to one **server**. Every repository is at `https://github.com/JuanenRac/<name>`; the full list with releases is in the [suite map](../SUITE_MAP.md). Nothing here has run a job on a machine: see [the guides' first page](README.md#read-this-before-anything-moves).

## By what you want to do

| You want to | Program | Command or window |
|---|---|---|
| draw a schematic and a board | EH3D-PHOENIX-PCB | `phoenix` |
| draw an enclosure or a mechanical part | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| look at Gerber and drill files | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| mill the copper of a board (isolation) | EH3D-ISOCAM | `eh3d-isocam` |
| drill a board on a Bungard CCD | EH3D-DRILLPRO, or EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| route a board on a Bungard CCD | EH3D-ROUTEPRO, or EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| cut a solder paste stencil | EH3D-STENCILCAM | `eh3d-stencilcam` |
| plan the placement of parts | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| 3D print | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| engrave or cut with a laser | EH3D-PHOENIX-LASER | `phoenix-laser` |
| run a G-code program on a CNC | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| correct Z for a table that is not flat | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| check a G-code program before running it | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| find fiducial marks in a picture | EH3D-VISION-STUDIO | `eh3d-vision` |
| keep a list of tools and their wear | EH3D-TOOL-MANAGER | `eh3d-tools` |
| start the programs from one place | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

The repositories around the design tool (the verifier, thermal simulation, manufacturing profiles, design history, project passport, component database, laboratory bridge, design explorer and validation laboratory) are early libraries with a command line, tried only on data made by their own tests. EH3D-HYDRA-BRIDGE is planned: it has a proposed contract with its identities and no adapter yet.

The plan tools `drillpro-plan` and `routepro-plan` are built from source; the release packages carry the programs with their screens.

## How the pieces connect

```text
 design                  CAM and checks                       machine
 ------                  --------------                       -------
 PHOENIX-PCB --Gerber--> ISOCAM, STENCILCAM, GERBERVIEWER
             --drill---> ISOCAM drills -> DRILLPRO ---------.
             --outline-> ISOCAM route  -> ROUTEPRO ---------+--> Bungard CCD (RS-232, USB, or NODE-BUNGARD)
             --positions-> PHOENIX-PNP                       |
 PHOENIX-CAD --STL-----> PHOENIX-3DP --G-code--> printer     |
             --DXF, SVG-> PHOENIX-LASER, PHOENIX-CNC         |
                                                             |
 DRILLPRO, ROUTEPRO, PHOENIX-CNC, PHOENIX-LASER, ... ---> EH3D-SERVER ---> nodes, GRBL controller, simulator
                                                             ^
                  STUDIO (web), ANDROID and IOS apps, touch screens
```

The arrows show which file or message one program makes for another. They are not a tested chain: no design has gone through all of it, and reading a file made by another program of the suite should be checked every time (open it, count the holes, look at the outline).

## The three ways programs share work

1. **Plain files**: Gerber, Excellon, HP-GL, DXF, SVG, STL, G-code, CSV.
2. **The `.eh3d` project**: one file with a branch for each program; a program writes only its own branch and says when what it made is out of date ([PROJECT_FILE.md](../PROJECT_FILE.md)).
3. **The server**: programs send jobs or keep results on EH3D-SERVER, which other clients then read ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS.md)). Every program works without it.

## Who may reach a machine

A machine is reached by a program directly (serial port or node, set in its machine file) or by the server. The web panel, the phone apps and the touch screens talk only to the server. With no configuration, DRILLPRO, ROUTEPRO and BUNGARD-GUI run on a **simulator** and move nothing.
