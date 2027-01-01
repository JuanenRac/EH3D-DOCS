# サーバーとクライアント

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*ネイティブ話者の確認を受けていない翻訳です。*

EH3D-SERVER はユーザー、機械、作業を管理し、機械上で作業を実行し、各クライアントに進行状況を伝えます。任意の構成要素です。**シミュレーターに対してテストされていますが、これを通じて機械を動かしたことはなく、これらのページの説明どおりに実際の CM5 へインストールしたこともありません。** 参照文書はそのリポジトリにあります：`docs/DEPLOY.md`（インストール）、`docs/API.md`（動作）、`docs/openapi.yaml`（経路）、`docs/AUTH.md`（ログイン）。

## 1. 起動する

お使いのシステム向けのパッケージを入手する（[INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_jpn.md)）か、EH3D-DRILLPRO と EH3D-ROUTEPRO の隣で `cargo build --release` でビルドします。`server.cfg.example` を `server.cfg` にコピーし、`eh3d-server` を起動します。既定では `127.0.0.1:18200` で待ち受けるため、**このコンピューターからしか届きません**。`eh3d-server --check` は起動せずに設定を検査します。

リリースから Raspberry Pi CM5 にサービスとしてインストールするには、[CM5 上のサーバー](../tutorials/TUTORIAL_SERVER_ON_CM5_jpn.md)に従ってください。

## 2. 管理者を作成する

ユーザーがいない間、サーバーはコンソールにセットアップコードを表示します。

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

下の Web パネルのフォームでも同じことができます。役割：**viewer** は閲覧のみ。**operator** は作業の準備、開始、確認もできます（機械の停止はどのログインでも可能、手順 5）。**administrator** はさらにユーザー、トークン、機械を管理します。

## 3. 機械を追加する

機械は `connection.kind` で接続方法を指定します：

| 種類 | 内容 | 作業 |
|---|---|---|
| `demo` | シミュレーター | 穴あけ、外形加工、G コード |
| `node` | EH3D-NODE-BUNGARD 経由の Bungard CCD（ノードのアドレスとトークン） | 穴あけ、外形加工 |
| `grbl` | サーバーのコンピューターのシリアルポートにある GRBL コントローラー。`--features serial` でビルドしたサーバーが必要（リリースパッケージはこの指定でビルドされています） | G コード |

まず `demo` で始めてください。作業はまず **ready**（準備完了）として保持され、勝手に始まることはありません。質問（工具交換、スピンドルやレーザーを入れる前の確認）を待っているときは、誰かが回答します。

## 4. Web パネル（EH3D-STUDIO）

Studio のパッケージをフォルダーに展開し、`server.cfg` の `studio_dir` にそのフォルダーを指定して再起動します。ブラウザーでサーバーのアドレス（`http://127.0.0.1:18200/`）を開きます。

## 5. ステーション：誰が機械を開始できるか

`auth_start_needs_station` が有効（既定）の場合、**登録済みステーション**で行ったログインだけが、動く機械の作業を開始、確認、再開、承認できます。それ以外のログインはスマートフォンと同じ扱いです。管理者は Studio の Security ページの Stations カード（または `POST /api/v1/auth/stations`）でステーションを登録します。`eh3dst_` で始まるキーは一度だけ表示されます。**どのログインでも機械は停止できます**。役割やステーションは問いません。スマートフォン アプリも、どのログインにも停止操作を表示します。すべての機械を停止するボタンと、機械またはその作業の停止です。唯一の例外は、専用の停止経路を持たないプラグインの機械で、その作業を取り消せるのはオペレーターだけです。その場合、アプリは閲覧者にすべての機械の停止を案内します。

## 6. コンピューターのプログラム

プログラムごとにトークンを作成します（`POST /api/v1/tokens`。一度だけ表示。指定しなければ 90 日有効）。機械の作業を開始するプログラムには、スコープ `jobs:start` を名指しで付ける必要があります。

DRILLPRO、ROUTEPRO、BUNGARD-GUI では機械ファイルに次を書きます：

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

その他のプログラム（ISOCAM、STENCILCAM、AUTOLEVEL、CAM-DEBUGGER、PHOENIX の各プログラム）は、主にサーバーへの結果の保存や作業の送信のために、独自の `server_address`、`server_token`、`server_machine` 設定を持ちます。設定は各 README に記載されています。

## 7. スマートフォンとタッチ画面

* **EH3D-ANDROID-CONTROL**：サーバーのアドレスとポート 18200 を入力してサインインします。機械と作業を表示し、作業の停止（二回確認）、作業の準備、質問への回答ができます。初期版を一台のスマートフォンにインストールして試しましたが、実際のサーバーに対して試したバージョンはありません。
* **EH3D-IOS-CONTROL**：同じルールを移植したものです。アプリはビルドも実行もしていません。
* **EH3D-NODE-BUNGARD-HMI と EH3D-NODE-HMI-GUI**：サーバーのクライアントとなるタッチ画面です。ファームウェアはモジュール上で動かしていません。

既定ではスマートフォンから機械を開始できません（手順 5）。

## 8. 他のコンピューターから接続する

サーバーのコンピューター自身で管理者を作成した後、`listen = 0.0.0.0:18200` を設定するか `network_open` を有効にします。サーバー自体は HTTPS を行いません。前段にプロキシを置き（EH3D-SERVER の `docs/DEPLOY.md`、HTTPS の節）、自分のネットワークか VPN の内側に置いてください。HTTPS がないとパスワードは平文で送られます。インターネットに公開しないでください。

## 9. 任意機能（すべて既定で無効）

3D プリンターの読み取り専用監視（`printers_enabled`）、部品実装ノード（`pnp_nodes_enabled`）、Studio からの更新（`updates_dir`）、ネットワークへのサーバー告知（`mdns_announce`）。`server.cfg.example` にすべてのキーが説明されており、Studio はリスクと共に表示します。`data_dir` はバックアップしてください。サーバーの記憶のすべてです。
