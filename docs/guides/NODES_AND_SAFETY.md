# Nodes, touch screens and safety

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

## The rule

**No program, node or screen of the suite is a safety device.** The emergency stop, the limit switches, the guards, the enclosure and the interlocks belong to the machine and are wired so that they work with every computer and board switched off. The software tries to fail towards stopping and refusing, but **none of this has been proved on real hardware**: no firmware of the suite has been flashed or run on a board.

## The boards

| Board | What it is for | State |
|---|---|---|
| EH3D-NODE-BUNGARD (ESP32-S3) | puts the RS-232 port of a Bungard CCD control unit on the network, reads its lamps, drives a spindle | firmware builds; never run on a board; the carrier board is a design on paper |
| EH3D-NODE-BUNGARD-AUX (ESP32-S3) | on the drill head: height of the table by laser, speed and temperature of the spindle, camera, LED ring, a protect output | firmware builds; never run; no sensor has been read |
| EH3D-NODE-BUNGARD-HMI, EH3D-NODE-HMI-GUI (ESP32-P4 screens) | touch panel next to a machine | images built; never run on a module; no link to a machine by hand yet |
| EH3D-NODE-PNP-HEAD, EH3D-NODE-PNP-FEEDER | head and tape feeders of a pick-and-place machine | rules and a simulator; experimental images released, **never run on a board** |

## What the node of the machine does when something goes wrong (tested on a computer only)

* Without the right token it accepts nothing that moves; with no token set it refuses control.
* Bytes are accepted only while the link is armed.
* A link that is quiet for 3 seconds (`idle_ms`) or drops: the queue is emptied, the drivers go off and the spindle speed goes to 0. A switch, off by default, lets it finish the queued job instead.
* Its panel has a stop button for administrators.
* It has a **physical emergency-stop input, turned off from the factory** (`machine.estop`): while it is off the node does not read a button wired to it. Turn it on with `estop.enabled` (the panel asks for the password again), wire the button as a normally closed loop to ground through a protected input (`docs/WIRING.md`) and try it, with a press and with a wire pulled off (`docs/HARDWARE_CHECKLIST.md`). It stops the spindle and the movement through the firmware, so it does not replace the stop circuit of the machine. The node does not see the limit switches except through the lamps.
* The link is not encrypted. Keep the nodes on a network of their own.

The node of the drill head opens its protect output when the spindle is too fast or too hot, and counts a silent temperature sensor as hot. That output is a signal for the stop line of the control unit, not a replacement for it: wire it so that a dead node stops the spindle.

A pick-and-place node goes to a safe state when it stops hearing the server and waits for a person.

## First set-up of a node (not yet tried on a board)

1. Download the `-complete.bin` of **your board** and check it ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY.md)).
2. Flash it by cable: `python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`.
3. Join the Wi-Fi `EH3D-SETUP-xxxxxx` that the node opens. Its password is the set-up code shown on the node's USB console.
4. Open `http://192.168.4.1/`, create the administrator, then set the network and, in **Machine**, a token of 8 to 64 characters.

This is the procedure of EH3D-NODE-BUNGARD (`docs/NODE_FIRMWARE.md`). The other nodes have their own `README.md` and `docs/`. Each node repository also has `docs/USER_MANUAL.md` and `docs/WIRING_AND_FLASHING.md`, in eight languages; the wiring of this node is in `docs/WIRING.md` too.

## Before the first job on a real machine

1. Read `docs/HARDWARE_CHECKLIST.md` of every board you use, and of EH3D-DRILLPRO for the serial connection. A failed stop test means: run no job.
2. Test the machine's own emergency stop with everything connected, and again with the computer off.
3. Set the travel, speed and spindle limits of your machine, conservative first.
4. Move each axis in small steps with no bit in the spindle. Check the direction and the distance with a ruler.
5. Run a job in the air, above the work, before cutting.
6. Stay at the machine, with the stop in reach, until it has finished.

## Switches that are conservative on purpose

The server's security and safety switches and the screens' gates (confirmation on screen, a latched hardware stop, spoken orders off) start in the strict position. A wrong or unknown value in a settings file is refused or falls back to the safe default. Loosening one is your decision: read what it does first.
