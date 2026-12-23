# Tutorial: the server on a Raspberry Pi CM5

You install EH3D-SERVER from a published release on a CM5, as a service that starts with the computer, with its web panel, backups and updates.

**What has been checked:** the steps come from the code, the files of `deploy/` and `docs/DEPLOY.md` of EH3D-SERVER. The release 0.3.7 was downloaded on a PC: its signatures and hash are right, and its content and the libraries its program asks for were read. **No command of this page has been run on a CM5**, and no machine was connected. The server is not a safety system.

## What this page does not know

The code and the deployment files say nothing about the carrier board, its pins or wiring, the storage, the preparation of the operating system, the network (addresses, names, Wi-Fi, firewall) or the location of the machines. Those are yours to decide. The words `cm5.local`, `CODE`, `NAME` and `A-LONG-PASSWORD` are placeholders.

## 1. Check the computer

`uname -m` must say `aarch64`, and `ldd --version` must show glibc **2.39 or later**: the program of the release asks for it. A system based on Debian 13 (trixie) has a new enough one; one based on Debian 12 (bookworm) has 2.36 and the program does not start there. In that case build it on the CM5 instead (section 11). The commands are for a system with `systemd` and `apt`.

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. Download the release

Write in `V` the number of the newest release of the server ([releases](https://github.com/JuanenRac/EH3D-SERVER/releases)); this page was written with 0.3.7. Run sections 2 to 4 in the same terminal, which keeps `V` and `P`.

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. Check who made it

The line with the key is the one of [RELEASE_KEY.md](../RELEASE_KEY.md). Go on only if both signatures say `Good "eh3d-release" signature`, the hash says `OK`, and the record names `JuanenRac/EH3D-SERVER` and your version. The last command gives the key to the update helper of section 10.

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. Install the service

The three folders must exist before the first start, also `/var/lib/eh3d-updates` if you never use updates: the unit lists them as writable and `systemd` does not start it without them. `--check` reads the settings without starting. The service runs as the user `eh3d`, in the group `dialout` for serial ports; if your system has no such group, change `SupplementaryGroups` in the unit. The program of the release is built with serial port support for GRBL controllers.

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

## 5. Make the administrator

While it has no user, the server writes a set-up code to its journal. Put it in place of `CODE`. The password has at least 8 characters; a command with a password stays in the history of the shell. The last command answers `ok`, or `degraded` when something is wrong with the data folder.

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Add the web panel (optional)

Write in `W` the newest release of [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases); this page was written with 0.3.3. Studio is then at the address of the server.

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

## 7. Reach it from other computers

After the installation only the CM5 itself reaches the server (`127.0.0.1:18200`). Choose one of two ways, after making the administrator. Keep it inside your own network or a VPN and do not open it to the internet.

### Plain HTTP

Passwords travel in clear text.

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### HTTPS with Caddy

Leave `listen` on `127.0.0.1:18200`. In the file, write the name of your CM5 where it says `cm5.local`. Copy `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` to each device and trust it. Behind the proxy also set `trust_forwarded_for = true` (or `login_ip_limit = 0`) in `server.cfg` and restart the server.

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. Nightly backups (recommended)

The timer copies the data folder every night and keeps 14 copies. They hold password hashes and node tokens: keep them private, and copy them to another disk.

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

## 9. Machines, stations and phones

Follow [The server and its clients](../guides/SERVER_AND_CLIENTS.md). Start with a `demo` machine.

## 10. Updates from Studio (optional)

The helper runs as root, needs access to GitHub and installs only signed releases, when an administrator asks. See [UPDATING.md](../UPDATING.md).

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. If the release program does not start

Build it on the CM5 from source: the repositories EH3D-SERVER, EH3D-COMMON, EH3D-DRILLPRO, EH3D-ROUTEPRO and EH3D-CORE-LIBS side by side, the siblings at the commits named in `.github/workflows/release-binaries.yml` of the version you want, then `cargo build --release --features serial` in EH3D-SERVER. Install `target/release/eh3d-server` in place of the program of the package. This has not been tried on a CM5.

## If something fails

| What you see | What to look at |
|---|---|
| ``version `GLIBC_2.39' not found`` | the computer has an older glibc: section 11 |
| `status=226/NAMESPACE` | one of the three folders of section 4 is missing |
| other computers get no answer | `listen` is still `127.0.0.1:18200`: section 7 |
| `403 https_required` | plain HTTP from an address outside a private network: use HTTPS |
| anything else | `journalctl -u eh3d-server` says why the service stopped |
