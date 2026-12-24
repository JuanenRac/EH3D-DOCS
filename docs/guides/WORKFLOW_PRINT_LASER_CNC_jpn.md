# 3D プリント、レーザー、CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

**このページの内容は実際のプリンター、レーザー、CNC で動かしたことがありません。PHOENIX 各プログラムのウィンドウは人が画面上で正しく動くのを確認していますが、項目ごとの点検はしていません。** プログラムの検査を通ったファイルが、あなたの機械にとって安全とは限りません。

実例：[CAD 部品から 3D プリントファイルまで](../tutorials/TUTORIAL_CAD_TO_3DP_jpn.md)と[レーザーと CNC でのプレート](../tutorials/TUTORIAL_LASER_AND_CNC_jpn.md)。

## 3D プリント（EH3D-PHOENIX-3DP、`phoenix-3dp`）

STL、OBJ、3MF を読み込み、独自の小さなスライサーでスライスし、Marlin、Klipper、RepRapFirmware、Bambu 向けの G コードを書き出します。プリンタープロファイルは公開データに基づき、実機で試したものはありません。

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

プロファイルの許容を超える温度や速度は、切り詰めずに拒否します。`--process draft|standard|fine|strong` で基本プロセスを選び、`--set "key=value;key=value"` で設定を変更します。プリンターとの接続（Moonraker、OctoPrint、Bambu）はシミュレーターでのみ試しており、Bambu プリンターへの直接接続はすべての命令が既定で無効です。サーバーはプリンターを**読み取り専用**で監視することもできます（[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_jpn.md)）。

## レーザー（EH3D-PHOENIX-LASER、`phoenix-laser`）

画像を彫刻し、SVG、DXF、LBRN2 の図面を切断または塗りつぶします。

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

各レイヤーの出力、速度、パス数、ビーム幅は設定ファイルで指定します（そのリポジトリの `docs/vector-settings.md`）。`verify` は指定した制限に照らしてプログラムを検査します。まず端材でキャリブレーショングリッドを作ってください。レーザーには筐体、適切な保護眼鏡、材料に合った換気、監視する人が必要です。有毒な煙を出す材料もあり、切ってはいけません。スイートのどのソフトウェアも、ビームの下に何があるかを知りません。

## CNC（EH3D-PHOENIX-CNC、`phoenix-cnc`）

ウィンドウは既定で**模擬**機械を操作します：位置、ジョグ、ゼロ、原点復帰、一時停止と停止のある G コードプログラム、テーブル上に描かれる軌跡。

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

模擬機械は直線移動のみ受け付けます。円弧、固定サイクル、プロービングは机上で検査と時間計算を行い、それらを含むプログラムはシミュレーター上ではその行で停止します。シリアルポートを開くのは GRBL、grblHAL、Marlin の場合だけで、いずれもシミュレーターでのみ試しています。ウィンドウの非常停止は安全回路ではありません。

### まずプログラムを確認する（EH3D-CAM-DEBUGGER）

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

所要時間（上限値）、材料内への早送り、テーブル外への移動、スピンドル停止中の切削、クランプ上を通るヘッドを報告します。警報があればコード 1、警告のみならコード 3 で終了します。

## 図面の出どころ

EH3D-PHOENIX-CAD（`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`）は筐体や部品を作ります。そのファイルを他の CAD で開いたことはなく、それを使って印刷や加工をしたこともありません。そのリポジトリの `docs/EXPORT.md` を参照してください。
