# Where the settings are

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

Most files are plain `key = value` lines, with `#` starting a comment. In most programs an unknown key or a value out of range is an error that names the line; the node screens instead keep the safe default and say which line they could not use. An option of the command line usually wins over the file.

| Program | File or place | How to see every key |
|---|---|---|
| EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (how the machine is reached, speeds, ramps) | the machine file: `%APPDATA%\EH3D\machine.cfg` (Windows), `~/.config/eh3d/machine.cfg` (Linux, macOS), or `--connection FILE`. Without the default file the job runs on the simulator | `machine.cfg.example` in the package; `docs/CONNECTION.md` of EH3D-DRILLPRO |
| Classic configuration and tool tables | `DRILLPRO.DCF`, `DRILLPRO.DTD`, `ROUTEPRO.RCF`, `ROUTEPRO.RTD` in the `--data` folder | the files in the package |
| Chosen number format of drill files | `DRILLPRO.FMT` in the data folder | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE` (`stencil.cfg`) | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`, `docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`; printer profiles are files of the same kind | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`, `phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | files in `config/` (rules, export profiles and others) | the `docs/` page of each function |
| EH3D-TOOL-MANAGER, EH3D-SUITE-LAUNCHER | `tools.cfg`, `launcher.cfg` | the `.example` file in the package |
| EH3D-SERVER | `server.cfg` beside it, or `--config FILE`; changes made on the Security page are kept in `policy.json` of the data folder and win over the file | `server.cfg.example`, `docs/settings-contract.json` |
| EH3D-STUDIO | no file: language, theme and refresh are kept in the browser | its Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | the README of EH3D-UPDATER |
| Nodes | one document in flash, edited in the node's web panel | the README of the node |
| Touch screens | `hmi.cfg` in the `config` partition of the module | `hmi.cfg.example` |
| Phone apps | inside the app: server address and login | - |

EH3D-CAM-DEBUGGER has no settings file of its own apart from the one for the server link; its limits are command-line options.

## Keys of the server link

Programs that talk to the server use `server_address` (`host:port`; empty means off), `server_token` and `server_machine`, in their own settings file or in the machine file. **A file that holds a token is a secret**: do not share it or attach it to a report.
