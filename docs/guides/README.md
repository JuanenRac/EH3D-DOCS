# User guides

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

Guides for the person who wants to use the suite. The reference pages one level up ([SUITE_MAP.md](../SUITE_MAP.md), [CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md), [ARCHITECTURE.md](../ARCHITECTURE.md)) describe what exists; these say how to go about using it. Each guide is also in Spanish, German, French, Italian, Japanese, Chinese and European Portuguese (the links at the top of each page); the translations have not been reviewed by a native speaker.

| Guide | Read it to |
|---|---|
| [OVERVIEW.md](OVERVIEW.md) | know which program does what and how they connect |
| [GETTING_STARTED.md](GETTING_STARTED.md) | try the suite on a computer, with no machine |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY.md) | download a release and check who made it |
| [WORKFLOW_PCB.md](WORKFLOW_PCB.md) | go from a board to Gerber, drill, isolation, routing, stencil and placement files |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC.md) | work with a 3D printer, a laser or a CNC |
| [FABRICATION.md](FABRICATION.md) | send a design to a factory, see who may read it, get the results back |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS.md) | run the server, sign in from the web, the programs and the phones |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY.md) | know what the boards do and what no software of the suite protects you from |
| [SETTINGS_FILES.md](SETTINGS_FILES.md) | find the file that holds a setting |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | read an exit code or a refusal |

Step-by-step jobs with every command are in the [tutorials](../tutorials/README.md), among them [the server on a Raspberry Pi CM5](../tutorials/TUTORIAL_SERVER_ON_CM5.md).

The words of the suite are in the [glossary](../GLOSSARY.md).

## Read this before anything moves

**The suite has been tested on computers, not on machines.** The one exception is the serial protocol of EH3D-DRILLPRO, which has moved the axes of one Bungard CCD MTC (the reference run and the moves of each axis). No whole job has run on a machine. No node or touch screen firmware has been run on a board. No laser has burned, no printer has printed and no board has been milled with any file of the suite. A person has seen on screen, working well, the windows of EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (not its newest safety change), EH3D-SUITE-LAUNCHER, EH3D-STUDIO and the PHOENIX programs (PCB, PNP, CAD, CNC, LASER and 3DP); those of the other programs have not been looked at on a screen. Seeing a window says nothing about hardware: no machine, camera or printer was used. When a guide says a thing works, it means the tests of its repository pass.

A program of the suite is never a safety system. Keep the emergency stop, the limits and the guards of the machine and its controller, and stay at the machine.
