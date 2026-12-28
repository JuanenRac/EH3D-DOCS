# ユーザーガイド

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

このスイートを使いたい人のためのガイドです。一つ上の階層の参照ページ（[SUITE_MAP.md](../SUITE_MAP.md)、[CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md)、[ARCHITECTURE.md](../ARCHITECTURE.md)）は「何があるか」を説明し、こちらは「どう進めるか」を説明します。各ガイドは英語、スペイン語、ドイツ語、フランス語、イタリア語、中国語、ヨーロッパポルトガル語でも読めます（各ページ上部のリンク）。翻訳はネイティブ話者の確認を受けていません。

| ガイド | 読むと分かること |
|---|---|
| [OVERVIEW.md](OVERVIEW_jpn.md) | どのプログラムが何をし、どうつながるか |
| [GETTING_STARTED.md](GETTING_STARTED_jpn.md) | 機械なしでコンピューター上でスイートを試す方法 |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_jpn.md) | リリースをダウンロードし、作成者を確認する方法 |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_jpn.md) | 基板から Gerber、ドリル、アイソレーション、外形加工、ステンシル、実装位置のファイルを作る流れ |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_jpn.md) | 3D プリンター、レーザー、CNC の使い方 |
| [FABRICATION_jpn.md](FABRICATION_jpn.md) | 設計を工場に渡し、誰が読めるかを知り、結果を受け取る |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_jpn.md) | サーバーを動かし、Web、各プログラム、スマートフォンからサインインする方法 |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_jpn.md) | 各ボードの役割と、スイートのどのソフトウェアも守ってくれないこと |
| [SETTINGS_FILES.md](SETTINGS_FILES_jpn.md) | 設定がどのファイルにあるか |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_jpn.md) | 終了コードや拒否の読み方 |

すべてのコマンドを含む手順書は[チュートリアル](../tutorials/README_jpn.md)にあります。[Raspberry Pi CM5 上のサーバー](../tutorials/TUTORIAL_SERVER_ON_CM5_jpn.md)もその一つです。

スイートの用語は[用語集](../GLOSSARY.md)（英語）にあります。

## 何かを動かす前に読んでください

**このスイートはコンピューター上でテストされたもので、機械上ではテストされていません。** 唯一の例外は EH3D-DRILLPRO のシリアルプロトコルで、Bungard CCD MTC の軸を動かしたことがあります（原点復帰と各軸の移動）。一つの作業全体が機械で実行されたことはありません。ノードやタッチ画面のファームウェアがボード上で動いたことはありません。スイートのファイルでレーザーが焼いたことも、プリンターが印刷したことも、基板が切削されたこともありません。EH3D-GERBERVIEWER、EH3D-STENCILCAM、EH3D-VISION-STUDIO、EH3D-AUTOLEVEL、EH3D-ISOCAM、EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-BUNGARD-GUI（最新の安全面の変更は除く）、EH3D-SUITE-LAUNCHER、EH3D-STUDIO、PHOENIX の各プログラム（PCB、PNP、CAD、CNC、LASER、3DP）のウィンドウは、人が画面上で正しく動くのを確認しています。その他のプログラムのウィンドウは画面で確認されていません。ウィンドウを見たことはハードウェアについて何も意味しません。機械、カメラ、プリンターは使っていません。ガイドが「動く」と言うのは、そのリポジトリのテストが通るという意味です。

スイートのプログラムは安全装置ではありません。機械とそのコントローラーの非常停止、リミット、ガードを維持し、機械のそばを離れないでください。
