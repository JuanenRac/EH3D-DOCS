# 設定の場所

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

ほとんどのファイルは単純な `key = value` の行で、`#` 以降はコメントです。多くのプログラムでは、未知のキーや範囲外の値は行番号を示すエラーになります。ノードの画面は代わりに安全な既定値を保ち、使えなかった行を表示します。コマンドラインのオプションは通常ファイルより優先されます。

| プログラム | ファイルまたは場所 | すべてのキーの確認方法 |
|---|---|---|
| EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-BUNGARD-GUI（機械への接続方法、速度、加減速） | 機械ファイル：`%APPDATA%\EH3D\machine.cfg`（Windows）、`~/.config/eh3d/machine.cfg`（Linux、macOS）、または `--connection FILE`。既定のファイルがなければ作業はシミュレーターで実行 | パッケージの `machine.cfg.example`、EH3D-DRILLPRO の `docs/CONNECTION.md` |
| クラシック設定と工具表 | `--data` フォルダーの `DRILLPRO.DCF`、`DRILLPRO.DTD`、`ROUTEPRO.RCF`、`ROUTEPRO.RTD` | パッケージ内のファイル |
| 選択したドリルファイルの数値書式 | データフォルダーの `DRILLPRO.FMT` | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE`（`stencil.cfg`） | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`、`docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`。プリンタープロファイルも同じ種類のファイル | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`、`phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | `config/` 内のファイル（ルール、書き出しプロファイルなど） | 各機能の `docs/` のページ |
| EH3D-TOOL-MANAGER、EH3D-SUITE-LAUNCHER | `tools.cfg`、`launcher.cfg` | パッケージの `.example` ファイル |
| EH3D-SERVER | 隣の `server.cfg` または `--config FILE`。Security ページでの変更はデータフォルダーの `policy.json` に保存され、ファイルより優先 | `server.cfg.example`、`docs/settings-contract.json` |
| EH3D-STUDIO | ファイルなし：言語、テーマ、更新間隔はブラウザーに保存 | Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | EH3D-UPDATER の README |
| ノード | フラッシュ内の一つの文書。ノードの Web パネルで編集 | ノードの README |
| タッチ画面 | モジュールの `config` パーティションの `hmi.cfg` | `hmi.cfg.example` |
| スマートフォンアプリ | アプリ内：サーバーのアドレスとログイン | - |

EH3D-CAM-DEBUGGER には、サーバー接続用のもの以外に独自の設定ファイルはありません。制限値はコマンドラインのオプションです。

## サーバー接続のキー

サーバーと通信するプログラムは、自身の設定ファイルまたは機械ファイルで `server_address`（`host:port`。空は無効）、`server_token`、`server_machine` を使います。**トークンを含むファイルは秘密情報です**。共有したり、報告に添付したりしないでください。
