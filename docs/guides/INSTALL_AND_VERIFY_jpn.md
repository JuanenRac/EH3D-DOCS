# リリースのインストールとダウンロードの検証

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

## リリースの中身

| ファイル | 内容 |
|---|---|
| パッケージ | プログラム（Windows 用は `.zip`、Linux と macOS 用は `.tar.gz`）、ファームウェアイメージ（`.bin`）、Android アプリ（`.apk`）、Studio のページ、またはソースアーカイブ |
| `<package>.sha256` | そのパッケージの SHA-256。ファイルが欠けずに届いたことを示します |
| `<package>.sig` | そのパッケージの OpenSSH 署名。作成者を示します（Android アプリには個別の署名はなく、記録の署名が対象にします） |
| `eh3d-release.json` | 記録：リポジトリ、バージョン、各ファイルのアーキテクチャ、サイズ、SHA-256 |
| `eh3d-release.json.sig` | 記録の署名 |
| `SHA256SUMS` | 多くのリリースにあります（すべてではありません）：リリースの他のファイルの SHA-256 をまとめた一覧 |

各パッケージには個別の `.sha256` があり、記録にはすべてが載っています。`SHA256SUMS` には署名がありません。`.sha256` と同じくファイルが欠けずに届いたことを示すだけなので、下記の署名の検証の代わりにはなりません。記録ができる前に公開されたリリースには、各ファイルの `.sha256` と `.sig` だけがあります。

## どのパッケージを選ぶか

| お使いの環境 | 末尾が次のファイルを選ぶ |
|---|---|
| Windows 64 ビット（32 ビット） | `windows-x86_64.zip`（`windows-x86.zip`） |
| PC の Linux | `linux-x86_64.tar.gz` |
| CM5 などの 64 ビット ARM の Linux | `linux-aarch64.tar.gz`（サーバー向けに公開） |
| Apple シリコン（Intel）の macOS | `macos-arm64.tar.gz`（`macos-x86_64.tar.gz`） |
| ノードまたはタッチ画面 | 最初のケーブル書き込みには `-complete.bin`、ノードのパネルからの更新には `-app.bin`。名前でボードも分かります（`s3-eth`、`s3-wifi`、`p4`） |

すべてのリポジトリがすべてのシステム向けに公開しているわけではありません。DRILLPRO と ROUTEPRO は、端末で動く `console` パッケージも公開しています。

## 検証する

1. パッケージと他の四つのファイルを一つのフォルダーに置きます。
2. リリースの公開鍵を `allowed_signers` という名前のファイルに保存します。保存する行とそのフィンガープリントは [RELEASE_KEY.md](../RELEASE_KEY.md) にあります。ダウンロードしたフォルダーからではなく、このリポジトリから取得してください。
3. 簡単な方法。Python と `ssh-keygen` を使い、このリポジトリのコピーから実行します：

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS`（終了コード 0）は、フォルダー内のすべてのファイルに裏付けがあることを意味します。`.sha256` と一致し、`.sig` が鍵の正しい署名であり、署名済みの記録と合っています。何にも裏付けられないファイル（フォルダーに追加されたファイルや、中にあるフォルダー）は名前が表示され、検査は失敗します。記録に載っているのにフォルダーにないファイルは、`--dir` では警告（`WARNING`）のみで、`--repo` と `--all` では失敗になります。終了コード 1 は何かが誤っていて、各行がその内容を示します。2 は使い方の誤りです。

4. 手動で行う場合（Linux、macOS）：

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

`<` のリダイレクトがない Windows PowerShell では：

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

応答は `Good "eh3d-release" signature` でなければなりません。次に `eh3d-release.json` を開き、目的のリポジトリとバージョン、そしてファイルとその SHA-256 が記載されていることを確認します。何か一致しなければ、そのファイルを実行しないでください。

署名を検証するのは OS ではなく利用者自身です。これは Windows や macOS のコード署名証明書ではありません。

## インストールする

デスクトップ版のプログラムにインストーラーは不要です。自分のフォルダーにアーカイブを展開し、中のプログラムを実行します。フォルダー内のファイルはまとめて置いてください（パッケージによっては、PDF 用ライブラリ、設定例、ガイドがプログラムの横にあります）。

* **サーバーと Web パネル**：[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_jpn.md) と EH3D-SERVER の `docs/DEPLOY.md`。
* **Android アプリ**：上記のとおりフォルダーを検証してから、その提供元からのインストールを許可して `.apk` をインストールします。更新が古いアプリに上書きできるのは、両方が同じ Android 鍵で署名されている場合だけです。
* **iPhone アプリ**：インストールできるパッケージはありません。Xcode を備えた Mac でビルドする必要があり、アプリ全体としてビルド・実行されたことはまだありません。
* **ノードのファームウェア**：[NODES_AND_SAFETY.md](NODES_AND_SAFETY_jpn.md)。ボード上で動かしたイメージはありません。

## 更新

CM5、開発用 PC、新しいインターフェースの更新方法は [UPDATING.md](../UPDATING.md) に、GitHub を使わずリリースのフォルダーから作業する方法は [LOCAL_WORK.md](../LOCAL_WORK.md) にあります。いずれも実際の環境を更新したことはまだありません。
