# Getting started, with no machine

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

This page takes a computer from nothing to a first result. Nothing here moves a machine.

## 1. Choose how to get a program

* **A release package** (no compiler needed): download it, check it and unpack it: [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY.md).
* **From source**: you need Git and a stable Rust toolchain (the README of each repository names the oldest version that works). Clone the repositories **side by side in one folder**, because several take code from their neighbours by path. EH3D-COMMON and EH3D-CORE-LIBS are the usual neighbours; ISOCAM needs GERBERVIEWER, ROUTEPRO needs DRILLPRO, the server needs DRILLPRO and ROUTEPRO, and BUNGARD-GUI needs COMMON, DRILLPRO and ROUTEPRO.

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO` (run in this repository) lists and clones what a repository needs; it has been tried on test repositories only.

## 2. Look at a board file

In EH3D-GERBERVIEWER:

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` opens in any web browser. With a release package, replace `cargo run --release --` with `eh3d-gerberview`.

## 3. Make isolation paths

In EH3D-ISOCAM:

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` ends with the code 1 when it finds a place where the tool does not fit, and also when it could not look at part of the layer.

## 4. Run the drilling program on its simulator

In EH3D-DRILLPRO, run `run.bat` (Windows) or `./run.sh` (Linux, macOS). With no machine file the job runs on the built-in simulator. The classic screens use `Alt` plus the highlighted letter to open a menu; `Esc` goes back.

## 5. Open a window

Programs built with their window open it when started with no arguments (from source: `cargo run --release --features gui`, or the name of the window program that the README gives). A person has seen on screen, working well, the windows of EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (not its newest safety change), EH3D-SUITE-LAUNCHER, EH3D-STUDIO and the PHOENIX programs (PCB, PNP, CAD, CNC, LASER and 3DP); those of the other programs have not been looked at on a screen. Seeing a window says nothing about hardware: no machine, camera or printer was used. Expect rough edges. The languages are English, Spanish, German, French, Italian, Japanese, Chinese and European Portuguese. Chinese and Japanese need a CJK font on the system.

## 6. Try the server with a simulated machine

Follow [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS.md): a machine with the connection `demo` is a simulator.

## Before you ever connect a real machine

Read [NODES_AND_SAFETY.md](NODES_AND_SAFETY.md). Then start with the machine's emergency stop within reach, the spindle without a bit, and no work on the table.
