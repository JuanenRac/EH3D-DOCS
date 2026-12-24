# はじめに（機械なし）

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

このページでは、コンピューターで最初の結果を得るまでを説明します。ここにある操作は機械を動かしません。

## 1. プログラムの入手方法を選ぶ

* **リリースパッケージ**（コンパイラー不要）：ダウンロードし、検証して展開します：[INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_jpn.md)。
* **ソースから**：Git と安定版の Rust ツールチェーンが必要です（動作する最も古いバージョンは各リポジトリの README にあります）。いくつかのリポジトリは隣のリポジトリのコードをパスで参照するため、**同じフォルダーに並べて**クローンしてください。EH3D-COMMON と EH3D-CORE-LIBS がよく必要になる隣です。ISOCAM は GERBERVIEWER を、ROUTEPRO は DRILLPRO を、サーバーは DRILLPRO と ROUTEPRO を、BUNGARD-GUI は COMMON、DRILLPRO、ROUTEPRO を必要とします。

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO`（このリポジトリで実行）は、リポジトリに必要なものを一覧表示してクローンします。テスト用リポジトリでのみ試しています。

## 2. 基板ファイルを見る

EH3D-GERBERVIEWER で：

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` はどの Web ブラウザーでも開けます。リリースパッケージの場合は `cargo run --release --` を `eh3d-gerberview` に置き換えます。

## 3. アイソレーションのパスを作る

EH3D-ISOCAM で：

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` は、工具が入らない場所を見つけたとき、および層の一部を調べられなかったときに、コード 1 で終了します。

## 4. 穴あけプログラムをシミュレーターで実行する

EH3D-DRILLPRO で `run.bat`（Windows）または `./run.sh`（Linux、macOS）を実行します。機械ファイルがなければ、作業は内蔵シミュレーターで実行されます。クラシック画面では `Alt` と強調表示された文字でメニューを開き、`Esc` で戻ります。

## 5. ウィンドウを開く

ウィンドウ付きでビルドされたプログラムは、引数なしで起動するとウィンドウを開きます（ソースから：`cargo run --release --features gui`、または README が示すウィンドウ版プログラム名）。EH3D-GERBERVIEWER、EH3D-STENCILCAM、EH3D-VISION-STUDIO、EH3D-AUTOLEVEL、EH3D-ISOCAM、EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-BUNGARD-GUI（最新の安全面の変更は除く）、EH3D-SUITE-LAUNCHER、EH3D-STUDIO、PHOENIX の各プログラム（PCB、PNP、CAD、CNC、LASER、3DP）のウィンドウは、人が画面上で正しく動くのを確認しています。その他のプログラムのウィンドウは画面で確認されていません。ウィンドウを見たことはハードウェアについて何も意味しません。機械、カメラ、プリンターは使っていません。粗い部分はあるものと考えてください。言語は英語、スペイン語、ドイツ語、フランス語、イタリア語、日本語、中国語、ヨーロッパポルトガル語です。中国語と日本語にはシステムに CJK フォントが必要です。

## 6. 模擬機械でサーバーを試す

[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_jpn.md) に従ってください。接続が `demo` の機械はシミュレーターです。

## 実機を接続する前に

[NODES_AND_SAFETY.md](NODES_AND_SAFETY_jpn.md) を読んでください。そのうえで、機械の非常停止に手が届く状態で、スピンドルに刃物を付けず、テーブルに何も置かずに始めてください。
