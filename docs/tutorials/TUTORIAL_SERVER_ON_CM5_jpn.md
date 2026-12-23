# チュートリアル：Raspberry Pi CM5 で動かすサーバー

公開済みのリリースから EH3D-SERVER を CM5 にインストールし、起動時に動くサービスにして、Web パネル、バックアップ、更新を設定します。

*この翻訳はネイティブスピーカーの確認を受けていません。*

**確認した内容：** 手順は EH3D-SERVER のコード、`deploy/` のファイル、`docs/DEPLOY.md` に基づきます。リリース 0.3.7 を PC にダウンロードし、署名とハッシュが正しいことを確かめ、内容とプログラムが要求するライブラリを読み取りました。**このページのコマンドは CM5 で一度も実行していません**。機械も接続していません。サーバーは安全装置ではありません。

## このページではわからないこと

コードと配置ファイルには、キャリアボード、そのピンや配線、ストレージ、OS の準備、ネットワーク（アドレス、名前、Wi-Fi、ファイアウォール）、機械の設置場所についての記載がありません。これらはご自身で決めてください。`cm5.local`、`CODE`、`NAME`、`A-LONG-PASSWORD` は置き換える値です。

## 1. コンピューターを確認する

`uname -m` が `aarch64` を表示し、`ldd --version` が glibc **2.39 以降** を示す必要があります。リリースのプログラムがこれを要求します。Debian 13 (trixie) ベースのシステムは条件を満たします。Debian 12 (bookworm) ベースは 2.36 のため、プログラムは起動しません。その場合は CM5 上でビルドしてください（第 11 節）。コマンドは `systemd` と `apt` のあるシステム向けです。

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. リリースをダウンロードする

`V` にはサーバーの最新リリースの番号を入れてください（[リリース](https://github.com/JuanenRac/EH3D-SERVER/releases)）。このページは 0.3.7 で書いています。第 2 節から第 4 節は、`V` と `P` が保持される同じ端末で実行してください。

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. 作成者を確認する

鍵の行は [RELEASE_KEY.md](../RELEASE_KEY.md) のものです。2 つの署名がどちらも `Good "eh3d-release" signature` と表示し、ハッシュが `OK` で、記録に `JuanenRac/EH3D-SERVER` と対象のバージョンがある場合だけ先へ進んでください。最後のコマンドは、第 10 節の更新ヘルパーに鍵を渡します。

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. サービスをインストールする

3 つのフォルダーは最初の起動前に必要です。更新を使わない場合でも `/var/lib/eh3d-updates` を作成してください。ユニットがこれらを書き込み可能として指定しているため、ないと `systemd` は起動できません。`--check` は起動せずに設定を読みます。サービスはユーザー `eh3d` として、シリアルポート用のグループ `dialout` で動きます。このグループがないシステムでは、ユニットの `SupplementaryGroups` を変更してください。リリースのプログラムは GRBL コントローラー用のシリアルポート対応でビルドされています。

```bash
tar -xzf $P.tar.gz
sudo useradd --system --home /var/lib/eh3d-server eh3d
sudo install -d -o eh3d /var/lib/eh3d-server /var/lib/eh3d-updates /etc/eh3d-server
sudo install -d /opt/eh3d-server
sudo install -m 755 $P/eh3d-server /opt/eh3d-server/
echo $V | sudo tee /opt/eh3d-server/.eh3d-version
cp $P/server.cfg.example server.cfg
sed -i 's|^data_dir = data$|data_dir = /var/lib/eh3d-server|' server.cfg
sudo install -m 600 -o eh3d server.cfg /etc/eh3d-server/server.cfg
sudo -u eh3d /opt/eh3d-server/eh3d-server --config /etc/eh3d-server/server.cfg --check
sudo install -m 644 $P/deploy/eh3d-server.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-server
systemctl status eh3d-server
```

## 5. 管理者を作成する

ユーザーがいない間、サーバーはジャーナルにセットアップコードを書き出します。`CODE` の代わりに入れてください。パスワードは 8 文字以上です。パスワードを含むコマンドはシェルの履歴に残ります。最後のコマンドは `ok` を返し、データフォルダーに問題があると `degraded` を返します。

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Web パネルを追加する（任意）

`W` には [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases) の最新リリースを入れてください。このページは 0.3.3 で書いています。以後、Studio はサーバーのアドレスで開けます。

```bash
mkdir -p ~/eh3d-release/studio && cd ~/eh3d-release/studio
W=0.3.3
U=https://github.com/JuanenRac/EH3D-STUDIO/releases/download/v$W
for f in eh3d-release.json eh3d-release.json.sig eh3d-studio-$W.tar.gz eh3d-studio-$W.tar.gz.sha256 eh3d-studio-$W.tar.gz.sig; do curl -fLO $U/$f; done
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-studio-$W.tar.gz.sig < eh3d-studio-$W.tar.gz
sha256sum -c eh3d-studio-$W.tar.gz.sha256
sudo install -d /opt/eh3d-studio
sudo tar -xzf eh3d-studio-$W.tar.gz --no-same-owner -C /opt/eh3d-studio
sudo sed -i 's|^studio_dir =$|studio_dir = /opt/eh3d-studio|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
cd ~/eh3d-release/server
```

## 7. 他のコンピューターから接続する

インストール直後は CM5 自身だけがサーバーに接続できます（`127.0.0.1:18200`）。管理者を作成した後で、次の 2 つの方法のどちらかを選んでください。自分のネットワークか VPN の内側に置き、インターネットには公開しないでください。

### 暗号化しない HTTP

パスワードは平文で送られます。

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### Caddy による HTTPS

`listen` は `127.0.0.1:18200` のままにします。ファイル内の `cm5.local` を CM5 の名前に書き換えます。`/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` を各端末にコピーして信頼させます。プロキシの後ろでは `server.cfg` に `trust_forwarded_for = true`（または `login_ip_limit = 0`）も設定し、サーバーを再起動してください。

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. 夜間バックアップ（推奨）

タイマーは毎晩データフォルダーをコピーし、14 世代を保持します。パスワードのハッシュとノードのトークンが含まれるため、非公開にし、別のディスクにもコピーしてください。

```bash
sudo install -d -o eh3d -m 700 /var/backups/eh3d-server
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-backup.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/backup.cfg.example /etc/eh3d-server/backup.cfg
sudo install -m 644 $P/deploy/eh3d-backup.service $P/deploy/eh3d-backup.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-backup.timer
sudo systemctl start eh3d-backup.service
sudo ls -l /var/backups/eh3d-server
```

## 9. 機械、ステーション、スマートフォン

[サーバーとクライアント](../guides/SERVER_AND_CLIENTS_jpn.md)（英語）に従ってください。最初は `demo` の機械から始めます。

## 10. Studio からの更新（任意）

ヘルパーは root で動き、GitHub への接続が必要で、管理者が依頼したときに署名済みのリリースだけをインストールします。[UPDATING.md](../UPDATING.md) を参照してください。

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. リリースのプログラムが起動しない場合

CM5 上でソースからビルドします。EH3D-SERVER、EH3D-COMMON、EH3D-DRILLPRO、EH3D-ROUTEPRO、EH3D-CORE-LIBS のリポジトリを並べて置き、隣のリポジトリは目的のバージョンの `.github/workflows/release-binaries.yml` に書かれたコミットにして、EH3D-SERVER で `cargo build --release --features serial` を実行します。パッケージのプログラムの代わりに `target/release/eh3d-server` をインストールします。CM5 では試していません。

## うまくいかないとき

| 表示や症状 | 確認すること |
|---|---|
| ``version `GLIBC_2.39' not found`` | glibc が古い：第 11 節 |
| `status=226/NAMESPACE` | 第 4 節の 3 つのフォルダーのどれかがない |
| 他のコンピューターから応答がない | `listen` が `127.0.0.1:18200` のまま：第 7 節 |
| `403 https_required` | プライベートネットワーク外からの暗号化しない HTTP：HTTPS を使う |
| その他 | `journalctl -u eh3d-server` でサービスが止まった理由がわかります |
