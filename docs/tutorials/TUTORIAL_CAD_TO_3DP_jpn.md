# チュートリアル: CAD 部品から 3D 印刷ファイルへ

EH3D-PHOENIX-CAD で電子機器用ケースを作り、トレイと平らなふたに分け、EH3D-PHOENIX-3DP で両方を G コードにします。

*ネイティブ話者による確認を受けていない翻訳です。*

**確認した内容:** 以下のコマンドはすべて公開されている Windows パッケージ（PHOENIX-CAD 0.2.2、PHOENIX-3DP 0.1.9）で実行しました。**何も印刷していません。** どのプリンタープロファイルも実機で試しておらず、他の CAD やスライサーでファイルを開いたこともありません。

## 始める前に

2 つのパッケージをダウンロードして検証します: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_jpn.md)（英語）。各プログラムはそのフォルダーから実行するかフルパスを指定します（Windows PowerShell では `.\name`）。全コマンドで `--lang en|es|de|fr|it|ja|zh|pt` が使えます。引用するメッセージを正確にするため、ここでは `en` を使います。

## 1. プロジェクトを作る

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

テンプレートは `box`、`plate`、`frame`、`assembly` です。ケースは外寸 104 × 64 × 35 mm、内寸 100 × 60 × 30 mm で、USB 穴、通気口、丸めた角、4 本のボス、ふたがあります。`check` は各手順を `valid` と表示し、基板の周りの余裕とともに `It fits` と報告します。

## 2. 寸法を変える

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` と `width` は内寸（mm）です。自分の値にして `check` をもう一度実行します。このチュートリアルは 100 と 60 のままにします。

## 3. ふたの手順を外す

ふたを有効にしたまま書き出した STL は **閉じた 1 つの立体** で、ふたは本体と一体です。トレイを開いた形で印刷するには、ふたを切ったバリエーションを保存して適用します:

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` は手順 `lid` を抑制した状態でプロジェクトを保存します。

## 4. 書き出して 2 つに切る

上面の壁は Z = 32 mm（底 2 mm と内寸 30 mm）から始まります。STL を書き出してそこで切ります:

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` は 104 × 64 × 32 mm、`lid-flat.stl` は 104 × 64 × 3 mm で、どちらも `Printable: closed, wound the same way everywhere and holds volume` で終わります。**この方法で作るふたはただの板で、ねじ穴も位置決めリップもありません。** 既存のファイルは `--overwrite` を付けない限り上書きされません。

ウィンドウ（`eh3d-phoenix-cad box.phoenixproj`）では同じ書き出しが **エクスポート** メニューにあります。

## 5. プリンターを選び、収まるか確認する

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

プリンターは一覧の名前で指定します。お使いの機種にしてください。`printers` は未検証のプロファイルに印を付けます。

## 6. スライスする

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

プロセスは `draft`、`standard`、`fine`、`strong` です。`--set "key=value;key=value"` で個別の設定を変え、`--filament ID` で一覧のフィラメントを選びます。この例ではトレイが 160 層で推定約 3 時間、ふたが 15 層で約 1 時間です。時間は推定値です。プロファイルの上限を超える温度や速度は下げずに拒否します。`check-profile` はメーカーが値を示していないため確認できなかった上限も知らせます。

## 印刷の前に

G コードをビューアーで開いて最初の数層を見て、開始部分（`G28`、温度）がお使いのプリンターに合うか確認し、最初の試行ではそばを離れないでください。部品はまだ印刷していません。基板とふたのはまり具合は最初の印刷で測ってください。
