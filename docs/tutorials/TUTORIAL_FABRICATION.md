# Tutorial: from a design to a factory and back

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

You take an invented product, a small indicator panel, put what a factory needs into one `.eh3d` file, make the signed package, play the factory, and import what comes back. Read the [fabrication guide](../guides/FABRICATION.md) first.

**What has been checked:** the steps were run on a computer with `eh3d-project` built from the main branch of EH3D-COMMON, on the example of the folder [fabrication_example](fabrication_example/), and `validate.py` of EH3D-SPEC accepts the three packages kept there. **No factory, chip, programmer or instrument took part. The lot that comes back is invented.** The firmware image is not a program.

## Before you start

You need git, Rust and Python 3.12 or later. The latest release of EH3D-COMMON may be older than these commands, so build the program from the main branch:

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

The program is then in `EH3D-COMMON/target/release` (or in your shared target folder). Copy the folders `code`, `firmware`, `assembly`, `test`, `product` and `factory` of `fabrication_example` into a new empty folder next to `EH3D-SPEC`, and work there. Keys and packages you make stay in that folder; do not publish the `.key` files.

## 1. Make the project

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

`validate` ends without errors. `list` shows the five branches. Look at `firmware/firmware.json`: it names the image with its size and SHA-256, and its `fuse` step is marked irreversible, so a program that programs chips has to ask a person on every unit.

## 2. Make the package for the factory

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` asks for a password for the key. The first `export` only shows the files that would leave and ends with code 3; nothing is written. Read the list: the profile `ems` takes `firmware`, `assembly`, `test` and `product`, and not `code`. It warns that `example-bootloader` is copyleft: whether you must offer its sources is your decision. Send `factory.eh3d` to the factory, and `owner.key.pub` by another way.

## 3. At the factory

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

The factory checks your signature first, then takes out the images and the test plan. Write the identifier that `info` shows between brackets on its first line into `factory/lots/lot-001/lot.json`, in place of `@PROJECT_ID@`. `units.jsonl` and `issues.jsonl` hold the invented results: one unit passes and one fails.

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

The factory signs with a key of its own and sends back `return.eh3d` and `factory.key.pub`. The return holds `production` and nothing of your design.

## 4. Import the results

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

The first command shows the lot, its units, the signature and the note of the defect, and ends with code 3. The second imports. Without `--pubkey` nothing is imported. Do not use `--accept-unsigned` with real results. Importing removes a signature of the project, so sign it again.

## The same with a window or a server

In EH3D-STUDIO, with `fabrication_enabled` on in EH3D-SERVER, open **Design and factory** and the card **Fabrication**: choose the file of a project, edit the branches and export the package. Studio saves the request of the server as `prepare.json` and you sign it on your computer:

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

Then give `sign.json` back to Studio and it downloads the signed package. See [signing a prepared package](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md). With no server, EH3D-SUITE-LAUNCHER does the same with its window or its command line (it does not edit the branches):

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## What this does not prove

A valid file is not a good product. The checks prove that the files arrived as they were written and that they were signed with the key you gave. Nothing here programs a chip or applies a limit of the test plan. A real example on firmware, still to be tried on a board, is the [pilot of EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT.md).
