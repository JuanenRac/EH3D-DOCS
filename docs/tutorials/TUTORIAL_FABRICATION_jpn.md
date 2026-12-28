# チュートリアル：設計から工場へ、そして戻るまで

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

架空の製品である小さな表示パネルを題材に、工場が必要とするものを 1 つの `.eh3d` ファイルに入れ、署名付きパッケージを作り、工場役を演じ、戻ってきたものを取り込みます。先に[製造ガイド](../guides/FABRICATION_jpn.md)を読んでください。

**確認した内容：** EH3D-COMMON のメインブランチからビルドした `eh3d-project` を使い、フォルダ [fabrication_example](fabrication_example/) の例でコンピュータ上で手順を実行しました。そこに置いた 3 つのパッケージは EH3D-SPEC の `validate.py` が受け付けます。**工場、チップ、書き込み器、測定器は一切関わっていません。戻ってくるロットは架空です。** ファームウェアイメージはプログラムではありません。

## 始める前に

git、Rust、Python 3.12 以降が必要です。EH3D-COMMON の最新リリースはこれらのコマンドより古い場合があるので、メインブランチからビルドしてください。

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

プログラムは `EH3D-COMMON/target/release`（または共有の target フォルダ）にできます。`fabrication_example` の `code`、`firmware`、`assembly`、`test`、`product`、`factory` フォルダを、`EH3D-SPEC` と並ぶ新しい空のフォルダにコピーして、そこで作業します。作った鍵とパッケージはそのフォルダに残ります。`.key` ファイルは公開しないでください。

## 1. プロジェクトを作る

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

`validate` はエラーなしで終わります。`list` は 5 つのブランチを表示します。`firmware/firmware.json` を見てください。イメージがサイズと SHA-256 付きで書かれ、`fuse` 手順は不可逆とされています。チップを書き込むプログラムは、個体ごとに人に確認しなければなりません。

## 2. 工場向けパッケージを作る

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` は鍵のパスワードを尋ねます。最初の `export` は外に出るファイルを表示するだけで、コード 3 で終了し、何も書き出しません。一覧を読んでください。`ems` プロファイルは `firmware`、`assembly`、`test`、`product` を含み、`code` は含みません。`example-bootloader` がコピーレフトであることを警告します。ソースを提供する必要があるかはあなたが判断します。`factory.eh3d` を工場に送り、`owner.key.pub` は別の方法で渡してください。

## 3. 工場で

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

工場はまず署名を確認し、次にイメージと試験計画を取り出します。`info` が 1 行目の括弧内に表示する識別子を、`factory/lots/lot-001/lot.json` の `@PROJECT_ID@` の代わりに書き込みます。`units.jsonl` と `issues.jsonl` には架空の結果があり、1 台が合格、1 台が不合格です。

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

工場は自身の鍵で署名し、`return.eh3d` と `factory.key.pub` を返します。返送には `production` だけがあり、設計は含まれません。

## 4. 結果を取り込む

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

最初のコマンドはロット、個体、署名、不具合のメモを表示し、コード 3 で終了します。2 つ目が取り込みます。`--pubkey` がなければ何も取り込みません。実際の結果に `--accept-unsigned` を使わないでください。取り込みでプロジェクトの署名は外れるので、署名し直します。

## 画面やサーバーで同じことをする

EH3D-SERVER で `fabrication_enabled` をオンにして EH3D-STUDIO の**設計と製造**を開き、**製造**カードを使います。プロジェクトのファイルを選び、ブランチを編集してパッケージを書き出します。Studio はサーバーの要求を `prepare.json` として保存するので、自分のコンピュータで署名します。

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

`sign.json` を Studio に戻すと、署名済みパッケージがダウンロードされます。[準備されたパッケージの署名](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md)を参照してください。サーバーがない場合は、EH3D-SUITE-LAUNCHER が画面かコマンドラインで同じことを行います（ブランチの編集はしません）。

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## これで証明できないこと

有効なファイルが良い製品とは限りません。検査が示すのは、ファイルが書かれたとおりに届き、指定した鍵で署名されたことです。ここではチップの書き込みも、試験計画の限界値の適用もしません。実際のファームウェアを使った例（基板では未試験）は [EH3D-NODE-BUNGARD のパイロット](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_jpn.md)です。
