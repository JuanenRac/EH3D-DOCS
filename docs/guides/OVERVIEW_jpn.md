# 概要：どのプログラムが何をし、どうつながるか

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

EH3D は小さな工房向けの独立したプログラム群です。それぞれ単独で役立ち、**ファイル**をやり取りします。機械を動かすプログラムは、作業を一台の**サーバー**に送ることもできます。各リポジトリは `https://github.com/JuanenRac/<name>` にあり、リリースを含む全一覧は[スイートの地図](../SUITE_MAP.md)にあります。ここにあるものは機械で作業を実行したことがありません。[ガイドの最初のページ](README_jpn.md)を参照してください。

## やりたいことから探す

| やりたいこと | プログラム | コマンドまたはウィンドウ |
|---|---|---|
| 回路図と基板を描く | EH3D-PHOENIX-PCB | `phoenix` |
| 筐体や機械部品を描く | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| Gerber とドリルファイルを見る | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| 基板の銅を削る（アイソレーション） | EH3D-ISOCAM | `eh3d-isocam` |
| Bungard CCD で基板に穴をあける | EH3D-DRILLPRO または EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| Bungard CCD で基板の外形を加工する | EH3D-ROUTEPRO または EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| はんだペースト用ステンシルを切る | EH3D-STENCILCAM | `eh3d-stencilcam` |
| 部品の実装を計画する | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| 3D プリントする | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| レーザーで彫刻・切断する | EH3D-PHOENIX-LASER | `phoenix-laser` |
| CNC で G コードプログラムを実行する | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| 平らでないテーブルの Z を補正する | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| 実行前に G コードプログラムを確認する | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| 画像内の基準マークを探す | EH3D-VISION-STUDIO | `eh3d-vision` |
| 工具とその摩耗の一覧を管理する | EH3D-TOOL-MANAGER | `eh3d-tools` |
| 一か所から各プログラムを起動する | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

設計ツールの周辺のリポジトリ（検証器、熱シミュレーション、製造プロファイル、設計履歴、プロジェクトパスポート、部品データベース、実験室ブリッジ、設計エクスプローラー、検証ラボ）はコマンドラインを持つ初期段階のライブラリで、自身のテストが作るデータでのみ試されています。EH3D-HYDRA-BRIDGE は計画中です。識別子を含む契約の案はありますが、アダプターはまだありません。

計画ツール `drillpro-plan` と `routepro-plan` はソースからビルドします。リリースパッケージには画面を持つプログラムが入っています。

## 各部のつながり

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

矢印は、あるプログラムが別のプログラム向けに作るファイルやメッセージを示します。テスト済みの一連の流れではありません。全工程を通した設計はなく、スイートの別のプログラムが作ったファイルを読むときは毎回確認してください（開いて、穴を数え、外形を見ます）。

## プログラムが作業を共有する三つの方法

1. **通常のファイル**：Gerber、Excellon、HP-GL、DXF、SVG、STL、G コード、CSV。
2. **`.eh3d` プロジェクト**：プログラムごとの枝を持つ一つのファイル。各プログラムは自分の枝だけに書き、作ったものが古くなると知らせます（[PROJECT_FILE.md](../PROJECT_FILE.md)）。
3. **サーバー**：プログラムは EH3D-SERVER に作業を送ったり結果を保存したりし、他のクライアントがそれを読みます（[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_jpn.md)）。どのプログラムもサーバーなしで動きます。

## 機械に届くのは誰か

機械には、プログラムが直接（機械ファイルで指定したシリアルポートまたはノード経由で）届くか、サーバーが届きます。Web パネル、スマートフォンアプリ、タッチ画面はサーバーとだけ通信します。設定がなければ、DRILLPRO、ROUTEPRO、BUNGARD-GUI は**シミュレーター**で動き、何も動かしません。
