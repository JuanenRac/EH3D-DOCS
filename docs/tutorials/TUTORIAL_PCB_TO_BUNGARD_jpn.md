# チュートリアル: プリント基板から Bungard 用プログラムへ

小さな基板（30 mm × 20 mm、抵抗 2 個、ビア 1 個）を、設計ファイルから EH3D-DRILLPRO と EH3D-ROUTEPRO が読み込むファイル（穴あけ、絶縁パス、外形）まで進めます。

*ネイティブ話者による確認を受けていない翻訳です。*

**確認した内容:** 以下のコマンドはすべて公開されている Windows パッケージ（PHOENIX-PCB 0.3.0、GERBERVIEWER 0.1.6、ISOCAM 0.2.7、DRILLPRO 0.3.1、ROUTEPRO 0.2.8）で実行し、3 つのファイルは機械なしで 2 つの Bungard 用プログラムに読み込みました。**穴あけも切削も一切していません。** このスイートで作業を最初から最後まで Bungard の実機で行ったことはありません。

## 始める前に

* パッケージをダウンロードして検証します: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_jpn.md)（英語）。展開したフォルダーから実行するか、フルパスを指定します。Windows PowerShell では現在のフォルダーのプログラムを `.\name` と書きます。
* サンプル基板は EH3D-PHOENIX-PCB リポジトリの `examples/tutorials/kicad/demo.kicad_pcb`、ルールファイルは `examples/tutorials/rules_relaxed.json` です。どちらも配布パッケージには含まれないので、リポジトリから取得してください。以下のコマンドは作業フォルダーにある前提です。

## 1. 基板を検査して製造ファイルを書き出す

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` は `Confirmed: 0` と `Inconclusive: 0` を表示します。`export` は新しいフォルダー `fab` に 10 個のファイルを書きます。`02_f_cu.gbr`（表面の銅箔）、`06_edge_cuts.gbr`（外形）、`drill_pth.drl`（スルーホール）、`manifest.json` などです。

## 2. 加工の前に確認する

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` は穴が銅箔の中にあると報告します（銅箔層が 1 つだけなので位置合わせの対象はありません）。`check` に外形を含めないでください。各層の中心を比べるため、銅箔が基板の中央にないと失敗します。`view.svg` をブラウザーで開き、寸法、穴、裏返しを確認します。

## 3. すべてのファイルの原点をそろえる

書き出された基板の Y 座標は負（0 から -20）です。ISOCAM の出力はすべて同じ量だけ移動し、正の値にして原点を共有します:

```text
--offset-x-mm 5 --offset-y-mm 25
```

これで基板は X 5～35 mm、Y 5～25 mm になります。プロットファイル（`.plt`）には `--hpgl-shift-negative no` も付けてください。**付けないと ISOCAM がプロットを独自に移動し、ドリルファイルと合わなくなります。**

## 4. 絶縁パス

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` の応答は `the tool fits between every piece of copper` です。結果は ROUTEPRO 用の HP-GL ファイルで、8 本のパス、1 回目がペン `SP1`、2 回目が `SP2` です。工具は 0.2 mm（`fine_tool_mm`）です。`eh3d-isocam config` で全設定と既定値を表示できます。裏面の層は反転が必要です（設定 `mirror`）。この例は表面のみです。G コード機の場合は `iso.nc` を書き出し、`eh3d-isocam simulate iso.nc` で確認します。

## 5. 穴と外形

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` には穴が 3 つあります: `T1`（0.3 mm、ビア）と `T2`（0.8 mm、パッド 2 個）。`outline.plt` は 1 本のパスで、直径 1 mm のカッター（`route_tool_mm`）の半径だけ外側にオフセット済みです。そのため ROUTEPRO の機械ファイルに `cutter_mm` を設定しないでください。二重にオフセットされます。

## 6. 穴あけ: EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang ja
```

機械ファイルがなければ内蔵シミュレーターで動きます。メイン画面には `合計 00003`、ファイル名、X 15.01～24.99 mm、Y 13.00～15.01 mm が表示されます。各ラベルの強調された文字キーでボタンを押します。実際の基板の前に:

* **位置差**（2 つの欄と、ヘッドを動かして設定する **原点移動** ボタン）: テーブル上のファイル原点の位置。パッケージの初期値は 2.50 mm です。
* **基板**（Z の下）: 基板の厚さ。初期値は 1.00 です。一般的な基板なら 1.60 を入力します。**下板** はその下の捨て板です。
* **工具**: 工具表。ファイルの `T1` が行 `01`、`T2` が行 `02` です（番号は直径ではありません）。パッケージでは 2 行とも **行程**（先端が基板を突き抜ける量）が 0.0 です。お使いのドリルに合わせて設定し、**送り** と **スピンドル** も確認します。
* **設定**: 範囲の値はテーブルの実寸です。
* **開始**: `スピンドルを始動しますか？`（**注意！**）と尋ね、工具ごとに **工具交換** を表示します。`Esc` で **中断されました / どうしますか？** が開き、**続行** と **中止** を選べます。

**読込** ボタンで別のファイルを開きます。`drillpro-console` は同じ画面を端末に描画します。

## 7. 絶縁と外形: EH3D-ROUTEPRO

ROUTEPRO は各ペンの深さを表から取ります。ペン `SP1` は行 `01` で切削します。**パッケージの表では行 01 と 02 が 2 パスで 1.8 mm の深さです。この表のままでは絶縁加工で基板が切り離されます。** 絶縁用に `ROUTEPRO.RTD` と `ROUTEPRO.RCF` のコピーを入れたフォルダーを作ります:

1. 2 つのファイルを新しいフォルダー `iso-tools` にコピーします。
2. `iso-tools/ROUTEPRO.RTD` の行 `01` と `02` を `0.1 01 0500 0200 60000`（深さ、パス数、送り、切り込み送り、スピンドル）に変え、行頭の番号は残します。端材で試すための出発値であり、検証済みの条件ではありません。

```bash
routepro iso.plt --data iso-tools --lang ja
routepro outline.plt --lang ja
```

1 つ目の画面は `合計 00008`、2 つ目は `合計 00001` で X 4.50～35.50 mm、Y 4.50～25.50 mm（カッター半径だけ大きい基板）です。**位置差** と **基板** を DRILLPRO と同じにし、**工具** を確認して **開始** を押します。外形は通常の表の行 `01`（1.8 mm、2 パス）を使います。

機械では、基板を動かさずに穴あけ、絶縁、外形の順に行うのが妥当です。

## 実機の前に

プログラムはシミュレーターで起動します。実機は `machine.cfg`（`machine.cfg.example` をコピー）で選び、それ以降は **開始で機械が動きます**。パッケージの `GUIDE_jpn.txt` と [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_jpn.md) を読んでください。最初はスピンドルに工具を付けず、電源スイッチに手を添えて試します。プログラムは安全装置ではありません。シリアルプロトコルで Bungard CCD MTC の軸を動かした実績はありますが、穴あけや切削の作業を実行したことはありません。
