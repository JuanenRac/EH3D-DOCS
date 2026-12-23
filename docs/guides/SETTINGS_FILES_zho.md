# 设置在哪里

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*本译文未经母语者审校。*

大多数文件是简单的 `key = value` 行，`#` 开始注释。在多数程序中，未知键或超范围的值是指明行号的错误；节点屏幕则保留安全默认值并指出哪一行无法使用。命令行选项通常优先于文件。

| 程序 | 文件或位置 | 如何查看所有键 |
|---|---|---|
| EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-BUNGARD-GUI（如何连接机器、速度、加减速） | 机器文件：`%APPDATA%\EH3D\machine.cfg`（Windows）、`~/.config/eh3d/machine.cfg`（Linux、macOS），或 `--connection FILE`。没有默认文件时作业在模拟器上运行 | 软件包中的 `machine.cfg.example`；EH3D-DRILLPRO 的 `docs/CONNECTION.md` |
| 经典配置和刀具表 | `--data` 文件夹中的 `DRILLPRO.DCF`、`DRILLPRO.DTD`、`ROUTEPRO.RCF`、`ROUTEPRO.RTD` | 软件包中的文件 |
| 钻孔文件选定的数字格式 | 数据文件夹中的 `DRILLPRO.FMT` | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE`（`stencil.cfg`） | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`、`docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`；打印机配置是同类文件 | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`、`phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | `config/` 中的文件（规则、导出配置等） | 各功能的 `docs/` 页面 |
| EH3D-TOOL-MANAGER、EH3D-SUITE-LAUNCHER | `tools.cfg`、`launcher.cfg` | 软件包中的 `.example` 文件 |
| EH3D-SERVER | 旁边的 `server.cfg`，或 `--config FILE`；在 Security 页面做的更改保存在数据文件夹的 `policy.json` 中并优先于文件 | `server.cfg.example`、`docs/settings-contract.json` |
| EH3D-STUDIO | 无文件：语言、主题和刷新保存在浏览器中 | 其 Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | EH3D-UPDATER 的 README |
| 节点 | 闪存中的一个文档，在节点网页面板中编辑 | 节点的 README |
| 触摸屏 | 模块 `config` 分区中的 `hmi.cfg` | `hmi.cfg.example` |
| 手机应用 | 应用内：服务器地址和登录 | - |

除服务器连接的文件外，EH3D-CAM-DEBUGGER 没有自己的设置文件；其限值是命令行选项。

## 服务器连接的键

与服务器通信的程序在自己的设置文件或机器文件中使用 `server_address`（`host:port`；留空表示关闭）、`server_token` 和 `server_machine`。**含有令牌的文件是机密**：不要分享，也不要附在报告中。
