# チュートリアル: 1 枚のプレートをレーザーと CNC で

同じ小さなプレート（穴と枠面付き）を、EH3D-PHOENIX-LASER でレーザー用、EH3D-PHOENIX-CNC で CNC 用に準備し、何かが動く前に各プログラムを確認します。

*ネイティブ話者による確認を受けていない翻訳です。*

**確認した内容:** 以下のコマンドはすべて公開されている Windows パッケージ（PHOENIX-LASER 0.2.4、PHOENIX-CNC 0.3.3、CAM-DEBUGGER 0.1.5）で、ファイルとシミュレーターを対象に実行しました。**焼きも切削もしておらず、実際のコントローラーは接続していません。** レーザーモード `$32=1` も同様です。

## 始める前に

パッケージをダウンロードして検証します: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_jpn.md)（英語）。レーザーのパッケージには、ここで使う `examples` フォルダー（`plate.svg`、`plate.dxf`、`plate.cfg`、`safety.cfg`）があります。CNC の部でもその `plate.dxf` を使います。`examples` があるフォルダーで、プログラムを `PATH` に置くかフルパスで指定して実行します。

レーザーには囲い、波長に合う保護眼鏡、排気、見張りの人が必要です。CNC には保護カバー、非常停止、しっかり固定したワークが必要です。このスイートのソフトウェアは安全装置ではありません。

## 第 1 部: レーザー

### 1. コントローラーのレーザーモード

GRBL コントローラーはレーザーモード `$32=1` にし、`$30` はプログラムの最大出力（`plate.cfg` では 1000）にします。`$32=0` では、ヘッドが止まっていてもビームが出続けることがあります。コントローラーの `$$` への応答をテキストファイルに保存して確認します（機械には何も送りません）:

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

`$32=0` だと終了コード `1` で、レーザーモードがオフだと知らせます。`$32=1` はお使いの送信ソフトで設定してください。`phoenix-laser grbl laser-mode on` はネットワーク接続のコントローラーにのみ使え（`--address HOST:PORT --confirm-write --confirm-dangerous`）、シミュレーター（`--simulator`）でしか試していません。

### 2. 端材でテスト

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

出力 20～80 % と速度 1000～3000 mm/min を組み合わせた 12 個の四角を書き出します。材料の端材に焼き、選んだ出力と速度を `.cfg` のレイヤーに書きます。

### 3. プログラムを作る

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` は色ごとの動作を示します。ここでは赤を 90 %、300 mm/min で 2 パス切断し、青を 25 % で彫刻します。`verify` は `verdict: pass` で終わります。

`--origin 40,40` の理由: 付けないと切り幅補正で切断線が -0.1 mm となりベッドの外に出ます。また `safety.cfg` は 0～25 mm のクランプ領域での照射を禁じています。その場合 `verify` は `verdict: FAIL` と理由を示します。設定ファイルには自分のベッド（`bed_x_mm`、`bed_y_mm`）と禁止領域を書いてください。

`plate.cfg` は切断パスごとに Z を 0.1 mm 下げます（`focus_step = -0.1`）。ソフトウェア制御の Z 軸がない機械ではこの行を削除します。

### 4. 枠取りしてから焼く

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang ja
```

`frame.nc` はレーザーを消したまま加工範囲の四角（39.9, 39.9 の位置に 38.2 × 23.2 mm）をなぞります。先に実行してヘッドの行き先を確認します。`checklist` は初回運転の手順を人がチェックするために表示します。その後、お使いのコントローラー用ソフトで `plate.nc` を送ります。

## 第 2 部: CNC

### 5. 図面からプログラムを作る

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` は 3 本のパスを読み、その上を深さ 1 mm、0.5 mm ずつ 2 回で切る動きを書きます（動作設定の `import_depth`、`import_pass`、`import_feed`）。工具中心が線上を通り、工具半径の補正はしません。`--report` は終了コード `1` で、**スピンドルが止まったまま** 切削することと、プログラムの終了がないことを警告します。

### 6. スピンドルと終了を追加する

`part.nc` をテキストエディターで開き、先頭に次の 2 行を入れます:

```text
M3 S10000
G4 P2
```

末尾には次の 2 行を入れます:

```text
M5
M30
```

`part-run.nc` として保存します。回転数は工具と材料に合わせてください。

### 7. 確認する

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

レポートは `Nothing looks wrong`、`eh3d-camdebug` は `no findings` と表示します: 38 × 23 mm、Z は -1～5 mm。クランプごとに `--clamp X0,Y0,X1,Y1,高さ` を追加します。これらはファイルを読むだけで、素材や工具は知りません。

### 8. シミュレーションの機械で試す

```bash
phoenix-cnc part-run.nc
```

ポートを指定しなければ、ウィンドウは **シミュレーションの** 機械を動かします。**開始** を押します。**一時停止**、**再開**、**プログラム停止** で実行を操作します。実際の GRBL コントローラーは `--grbl PORT`（シリアル対応のビルド）で選び、`--start` と一緒に `--start-real` も必要です。どのコントローラー方言もシミュレーターでのみ試しています。最初の実切削の前に、工具がワークに触れない状態でゼロを設定し（**XYZ ゼロ**）、素材の上で一度空運転し、非常停止に手を添えてください。

## レーザープログラムを CAM-DEBUGGER で見る

`eh3d-camdebug check plate.nc --laser --table 300,200` はレーザープログラムも読みます。`focus_step` の Z 移動があるため、表面より下の早送りを報告します（Z = 0 を材料上面とみなします）。これは焦点の段階移動によるものなので、自分の Z ゼロ位置を踏まえて判断してください。
