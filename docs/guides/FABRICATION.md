# Fabrication: from a design to a factory and back

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

A `.eh3d` project can carry what somebody else needs to make the product, and bring back what was made. This guide says what goes in, who may see it and what leaves. The job with every command is in the [tutorial](../tutorials/TUTORIAL_FABRICATION.md), with an invented example.

**Tried on computers only.** No factory, assembler, chip programmer or instrument has taken part, and no real lot has come back. The format is version 1.1 of [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC). The programs described here may be newer than their latest release: check the CHANGELOG of each one.

## The branches

| Branch | What it holds |
|---|---|
| `code` | the sources of each software project, the build command as text, the licence inventory |
| `firmware` | the built images with size, SHA-256 and address, the programming steps, the licence inventory |
| `assembly` | parts, assembly steps with pictures, tightening torques |
| `test` | the test plan: steps, instruments, limits, the firmware used to test |
| `production` | lots and units: serial numbers, what was programmed and measured, nonconformities |
| `product` | variants, labels, packaging, manuals, declarations, spare parts, support address |

The other branches of the project (board, fabrication data, placements, CAD, machine programs) are not repeated here. Nothing in a branch is built, run or programmed because a program opened the file. A limit of a test plan is information: it does not allow a voltage or a movement.

## Where to do it

| Task | EH3D-STUDIO with EH3D-SERVER | EH3D-SUITE-LAUNCHER (no server) | `eh3d-project` of EH3D-COMMON |
|---|---|---|---|
| Write the branches | forms for `code`, `firmware`, `assembly`, `test`, `product` | lists them only | from a folder per branch |
| Make a signed package | yes; the signature is made with `eh3d-project sign-request` | yes | yes |
| Encrypt branches with a password | when the package is made | no | `encrypt-branch` |
| Import the results of a lot | yes, with the public key of the factory | yes | yes |
| Take results with no verified signature | not offered | only with an option that is off | only with `--accept-unsigned` |

In Studio it is the card **Fabrication** of the page **Design and factory**. It needs the switch `fabrication_enabled` of the server, which is off until an administrator turns it on; until then the server answers `409 fabrication_off`. The phone apps and the touch screens have no Fabrication section.

## Who sees what on the server

| Action | Least role |
|---|---|
| See the branches, download a file of them, see what a package would hold | viewer |
| Make a file, write a branch, make and sign a package, inspect and import results | operator |
| The profile `developer`, or a package with sources marked | administrator |
| Read the sources, or download the whole file of a project that holds them | administrator |

A token also needs the scopes `projects:read` or `projects:write`, and the person must have access to the project. The launcher and the command line have no roles: whoever can read the file can read everything in it that is not encrypted.

## Sources, secrets and licences

* **Sources** are `code`, the design in `cad` and the imported originals under `origin/`. They leave only in the profile `developer`, or when a person marks them by hand for that export.
* **Secrets** are refused when a branch is written and when a package is made: private keys, saved passwords and tokens. A check of names and text cannot find every secret; look at the list of files before you send it.
* **Licences:** `firmware` cannot leave without its inventory. A component that is copyleft or of unknown licence is named in a warning. The program does not decide whether you must offer the sources.
* **Encryption:** names, sizes and the list of branches stay readable. Send the password by another way than the file. `common`, `firmware` and `production` are not encrypted by the server.
* **Personal data** is not allowed in `production`: operators and stations are codes. A note is free text, so read the notes you receive.

## The package for a factory

| Profile | Branches it takes |
|---|---|
| `pcb-fab` | `manufacturing`, and `pcb` if you add it |
| `assembly` | `manufacturing`, `pnp`, `assembly`, and `pcb` if you add it |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` |
| `developer` | every branch, sources included |
| `return` | `production` only (what the factory sends back) |

A profile takes only the branches the project has. The package is a new file; the project is not changed. It is shown before it is written and it is signed with the Ed25519 key of the owner, on the computer of the owner. The secret key is never sent to the server, and the browser never asks for it. Give the factory the public key (the `.pub` file) by a way other than the package.

## Lots and results

The factory returns one file per lot, signed with its own key. The owner imports it: a lot of another project is refused, a return with no signature that verifies against the key you give is refused, and a lot that is already there with other content is replaced only if you say so. Importing removes the signature of the project: sign it again.

## What this does not do

It does not program chips, drive test instruments or check that the factory did what the plan says. The programming results are what the factory wrote. Flashing by cable does not check the signature of an image unless the chip itself does. A signature says who made the file, not that the product is safe or meets a standard. A worked example on real firmware is the [manufacturing pilot of EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT.md); its test on a board is still to be done.
