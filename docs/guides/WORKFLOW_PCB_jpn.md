# 基板から機械用ファイルまで

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

以下の手順はスイートのプログラムをつなげたものです。各コマンドはそれぞれのプログラムの文書に基づきますが、**全工程が最初から最後まで実行されたことはなく、この方法で作ったものが切削、穴あけ、切断、実装されたことはなく、PHOENIX-PCB の Gerber とドリルファイルを他のツールで開いたこともありません。** 次の手順に進む前に各ファイルを確認してください。大文字の名前はご自分のものに置き換えてください。

小さな基板での実例は[PCB から Bungard プログラムまでのチュートリアル](../tutorials/TUTORIAL_PCB_TO_BUNGARD_jpn.md)にあります。

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. 基板

EH3D-PHOENIX-PCB（`phoenix`）は独自のエディターを持ち、EAGLE と KiCad の設計を読み込み（試作段階のリーダー）、基板を検査します。八言語のチュートリアルはそのリポジトリの `docs/tutorials/` にあります。まず [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md) を読んでください。別の設計ツールの基板は、そのツールが出力する Gerber と Excellon ファイルを使って手順 3 に進めます。

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` は層ごとに一つの Gerber X2 ファイル（`NN_<layer>.gbr`）、`drill_pth.drl` と `drill_npth.drl`、`placement.csv`、`bom.csv`、そして各ファイルの SHA-256 を持つ `manifest.json` を書き出します。書き込む前にファイルを読み戻し、既存のファイルは決して置き換えません。詳細はそのリポジトリの `docs/EXPORT.md` を参照してください。

## 2. 削る前に確認する

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

画像を確認します：ミリ単位の寸法、銅の内側にある穴、重なった層、反転した面。

## 3. 銅のアイソレーション（EH3D-ISOCAM）

**すべてのファイルで原点を 1 つに。** ISOCAM は座標が負にならないようにプロット（`.plt`）を移動しますが、ドリル ファイルはそのままにします。KiCad の基板は通常 Y が負なので、外形が穴からずれて切られてしまいます。`isolate`、`drills`（手順 4）、`route`（手順 5）には、すべての座標が正になる大きさの同じ `--offset-x-mm` と `--offset-y-mm` を指定し、すべてのプロットに `--hpgl-shift-negative no` を付けてください。[チュートリアル](../tutorials/TUTORIAL_PCB_TO_BUNGARD_jpn.md)では、その例の基板の数値を計算しています。

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

出力は `.nc` なら G コード、`.plt` なら HP-GL、`.dxf` なら DXF です。工具径、深さ、送り、裏面の反転は設定項目です。`eh3d-isocam config` が全項目と既定値を表示し、`--config FILE` または同名のオプションで変更できます。ISOCAM は指示しない限りパス間の銅を除去しません（`rubout-area`）。

## 4. 穴あけ（EH3D-DRILLPRO、Bungard CCD）

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan`（下の `routepro-plan` も同様）はリリースパッケージに含まれません。ソースのコピーから `cargo run --release --bin drillpro-plan -- holes.ncd` で実行します。開始時と同じ穴、工具、機械ファイルを使って机上で作業を計算し（`--data DIR` は工具表と設定のあるフォルダー）、各軸がどこまで動くかを報告します。数値の書式が示されていないドリルファイルは、選択する（`--drill-format`）まで拒否されます。穴の数と外接矩形の大きさを基板と比べてください。その後 `drillpro` でファイルを開きます。機械ファイルがなければシミュレーターで実行されます。

## 5. 外形加工（EH3D-ROUTEPRO）

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO は HP-GL を読みます（`IN`、`SP`、`PU`、`PD`、`PA`、`PR`。その他の命令は数えて無視します）。各ペンの深さ、パス数、送りは工具表にあります。`eh3d-isocam route` は外形をカッター半径（`route_tool_mm`、既定は 1 mm）だけ既に外側へずらしています。そのため、そのプロットを使うときは機械ファイルに `cutter_mm` を書かないでください。ROUTEPRO がパスをもう一度ずらし、基板が大きくなります。`cutter_mm` は実寸で描いた外形にだけ使います。EH3D-BUNGARD-GUI はドリルと HP-GL のファイル、Gerber と DXF の外形を開き、両方の作業を実行します。

## 6. 平らでないテーブル

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` は高さマップで Z を補正し、`--arcs cut` を指定しない限り円弧を拒否します。これまでのマップは模擬プローブ（`eh3d-autolevel demo-map`）によるもので、実際のテーブルは測定していません。

## 7. はんだペースト用ステンシル（EH3D-STENCILCAM）

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` はペーストが抜けない開口を報告します。出力はレーザー用の G コードまたはプロッター用の HP-GL です。レーザーの切り幅（カーフ）は測定して指定する必要があります（`--kerf`）。ステンシルを実際に切ったことはありません。

## 8. 部品の実装（EH3D-PHOENIX-PNP）

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

KiCad の位置ファイルと CSV 表を読みます。まず `parts` を実行し、裏面部品の回転を含めて正しく解釈されたか確認してください。フィーダーの表は自分で書きます（リポジトリに例があります）。すべて模擬機械上で動きます。このプログラムは機械を動かさず、カメラもありません。

## 一つのプロジェクト内で同じ作業を行う

`eh3d-isocam project isolate FILE.eh3d`、`drillpro-plan project plan FILE.eh3d`、`routepro-plan project ...`、`eh3d-stencilcam project convert FILE.eh3d` は、`.eh3d` プロジェクト内の作業を処理し、結果を自分の枝に保存し、その後に作業が変更されると知らせます（[PROJECT_FILE.md](../PROJECT_FILE.md)）。
