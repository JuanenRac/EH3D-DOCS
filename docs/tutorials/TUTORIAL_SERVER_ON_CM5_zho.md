# 教程：在 Raspberry Pi CM5 上运行服务器

从已发布的版本在 CM5 上安装 EH3D-SERVER，使其作为开机启动的服务运行，并配置网页面板、备份和更新。

*本译文未经母语者审校。*

**已核实的内容：** 步骤来自 EH3D-SERVER 的代码、`deploy/` 中的文件和 `docs/DEPLOY.md`。0.3.7 版本已在一台 PC 上下载：签名和哈希正确，并读取了其内容及程序所要求的库。**本页的任何命令都没有在 CM5 上执行过**，也没有连接任何机器。服务器不是安全系统。

## 本页无法说明的内容

代码和部署文件没有说明载板、引脚或接线、存储、操作系统的准备、网络（地址、名称、Wi-Fi、防火墙）以及机器的位置。这些由您决定。`cm5.local`、`CODE`、`NAME` 和 `A-LONG-PASSWORD` 是需要替换的占位符。

## 1. 检查计算机

`uname -m` 必须显示 `aarch64`，`ldd --version` 必须显示 glibc **2.39 或更高**：发布版的程序要求此版本。基于 Debian 13 (trixie) 的系统满足要求；基于 Debian 12 (bookworm) 的系统为 2.36，程序无法启动。这种情况请在 CM5 上编译（第 11 节）。这些命令适用于带 `systemd` 和 `apt` 的系统。

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. 下载发布版

在 `V` 中填写服务器最新发布版的版本号（[发布版](https://github.com/JuanenRac/EH3D-SERVER/releases)）；本页以 0.3.7 编写。第 2 至 4 节请在同一个终端中执行，以保留 `V` 和 `P`。

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. 核实发布者

密钥那一行取自 [RELEASE_KEY.md](../RELEASE_KEY.md)。只有当两个签名都显示 `Good "eh3d-release" signature`、哈希显示 `OK`、且记录中写明 `JuanenRac/EH3D-SERVER` 和您的版本时，才可继续。最后一条命令把密钥交给第 10 节的更新助手。

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. 安装服务

首次启动前三个文件夹必须存在，即使从不使用更新，也要有 `/var/lib/eh3d-updates`：单元文件将它们声明为可写，缺少时 `systemd` 无法启动服务。`--check` 只读取设置而不启动。服务以用户 `eh3d` 运行，并加入用于串口的 `dialout` 组；如果系统没有该组，请修改单元中的 `SupplementaryGroups`。发布版程序编译时带有用于 GRBL 控制器的串口支持。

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

## 5. 创建管理员

在还没有用户时，服务器会把设置代码写入日志。用它替换 `CODE`。密码至少 8 个字符；包含密码的命令会保留在 shell 历史中。最后一条命令返回 `ok`，当数据文件夹有问题时返回 `degraded`。

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. 添加网页面板（可选）

在 `W` 中填写 [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases) 的最新发布版；本页以 0.3.3 编写。之后可在服务器地址打开 Studio。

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

## 7. 从其他计算机访问

安装后只有 CM5 本机能访问服务器（`127.0.0.1:18200`）。创建管理员之后，从两种方式中选择一种。请把它限制在自己的网络或 VPN 内，不要向互联网开放。

### 不加密的 HTTP

密码以明文传输。

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### 使用 Caddy 的 HTTPS

`listen` 保持为 `127.0.0.1:18200`。在文件中把 `cm5.local` 改为您的 CM5 名称。把 `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` 复制到每台设备并设为受信任。使用代理时，还要在 `server.cfg` 中设置 `trust_forwarded_for = true`（或 `login_ip_limit = 0`）并重启服务器。

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. 夜间备份（建议）

定时器每晚复制数据文件夹并保留 14 份。备份包含密码哈希和节点令牌：请妥善保密，并复制到另一块磁盘。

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

## 9. 机器、工作站和手机

请按照[服务器与客户端](../guides/SERVER_AND_CLIENTS_zho.md)（英文）操作。先从 `demo` 机器开始。

## 10. 从 Studio 更新（可选）

更新助手以 root 运行，需要访问 GitHub，并且仅在管理员要求时安装已签名的发布版。参见 [UPDATING.md](../UPDATING.md)。

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. 如果发布版程序无法启动

在 CM5 上从源代码编译：将 EH3D-SERVER、EH3D-COMMON、EH3D-DRILLPRO、EH3D-ROUTEPRO 和 EH3D-CORE-LIBS 仓库并排放置，相邻仓库切换到所需版本的 `.github/workflows/release-binaries.yml` 中指定的提交，然后在 EH3D-SERVER 中执行 `cargo build --release --features serial`。用 `target/release/eh3d-server` 代替软件包中的程序。此方法尚未在 CM5 上试过。

## 出现问题时

| 现象 | 检查什么 |
|---|---|
| ``version `GLIBC_2.39' not found`` | 计算机的 glibc 版本较旧：第 11 节 |
| `status=226/NAMESPACE` | 缺少第 4 节的三个文件夹之一 |
| 其他计算机得不到响应 | `listen` 仍为 `127.0.0.1:18200`：第 7 节 |
| `403 https_required` | 从专用网络之外的地址使用不加密的 HTTP：请改用 HTTPS |
| 其他情况 | `journalctl -u eh3d-server` 会说明服务停止的原因 |
