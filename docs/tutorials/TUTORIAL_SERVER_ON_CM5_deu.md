# Anleitung: der Server auf einem Raspberry Pi CM5

Sie installieren EH3D-SERVER aus einem veröffentlichten Release auf einem CM5, als Dienst, der mit dem Rechner startet, mit Weboberfläche, Sicherungen und Aktualisierungen.

*Übersetzung ohne Prüfung durch Muttersprachler.*

**Was geprüft wurde:** Die Schritte stammen aus dem Code, den Dateien in `deploy/` und `docs/DEPLOY.md` von EH3D-SERVER. Das Release 0.3.7 wurde auf einem PC heruntergeladen: Signaturen und Prüfsumme stimmen, und sein Inhalt sowie die vom Programm verlangten Bibliotheken wurden gelesen. **Kein Befehl dieser Seite wurde auf einem CM5 ausgeführt**, und keine Maschine war angeschlossen. Der Server ist kein Sicherheitssystem.

## Was diese Seite nicht weiß

Code und Bereitstellungsdateien sagen nichts über Trägerplatine, Pins oder Verdrahtung, Speicher, Einrichtung des Betriebssystems, Netzwerk (Adressen, Namen, WLAN, Firewall) oder den Standort der Maschinen. Das entscheiden Sie. `cm5.local`, `CODE`, `NAME` und `A-LONG-PASSWORD` sind Platzhalter.

## 1. Den Rechner prüfen

`uname -m` muss `aarch64` ausgeben und `ldd --version` glibc **2.39 oder neuer**: Das Programm des Releases verlangt sie. Ein System auf Basis von Debian 13 (trixie) hat eine ausreichende; eines auf Basis von Debian 12 (bookworm) hat 2.36, dort startet das Programm nicht. Übersetzen Sie es dann auf dem CM5 (Abschnitt 11). Die Befehle gelten für ein System mit `systemd` und `apt`.

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. Das Release herunterladen

Tragen Sie in `V` die Nummer des neuesten Server-Releases ein ([Releases](https://github.com/JuanenRac/EH3D-SERVER/releases)); diese Seite entstand mit 0.3.7. Führen Sie die Abschnitte 2 bis 4 im selben Terminal aus, es behält `V` und `P`.

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. Prüfen, wer es erstellt hat

Die Zeile mit dem Schlüssel stammt aus [RELEASE_KEY.md](../RELEASE_KEY.md). Fahren Sie nur fort, wenn beide Signaturen `Good "eh3d-release" signature` melden, die Prüfsumme `OK` ist und der Eintrag `JuanenRac/EH3D-SERVER` und Ihre Version nennt. Der letzte Befehl gibt den Schlüssel an den Aktualisierungshelfer aus Abschnitt 10.

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. Den Dienst installieren

Die drei Ordner müssen vor dem ersten Start existieren, auch `/var/lib/eh3d-updates`, wenn Sie nie aktualisieren: Die Unit führt sie als beschreibbar, und `systemd` startet sie ohne diese nicht. `--check` liest die Einstellungen, ohne zu starten. Der Dienst läuft als Benutzer `eh3d` in der Gruppe `dialout` für serielle Schnittstellen; fehlt diese Gruppe, ändern Sie `SupplementaryGroups` in der Unit. Das Programm des Releases ist mit serieller Unterstützung für GRBL-Steuerungen übersetzt.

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

## 5. Den Administrator anlegen

Solange es keinen Benutzer gibt, schreibt der Server einen Einrichtungscode ins Journal. Setzen Sie ihn anstelle von `CODE` ein. Das Passwort hat mindestens 8 Zeichen; ein Befehl mit Passwort bleibt im Verlauf der Shell. Der letzte Befehl antwortet `ok`, oder `degraded`, wenn mit dem Datenordner etwas nicht stimmt.

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Die Weboberfläche hinzufügen (optional)

Tragen Sie in `W` das neueste Release von [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases) ein; diese Seite entstand mit 0.3.3. Studio ist dann unter der Adresse des Servers erreichbar.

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

## 7. Zugriff von anderen Rechnern

Nach der Installation erreicht nur der CM5 selbst den Server (`127.0.0.1:18200`). Wählen Sie einen von zwei Wegen, nachdem der Administrator angelegt ist. Lassen Sie ihn in Ihrem eigenen Netz oder einem VPN und öffnen Sie ihn nicht zum Internet.

### Unverschlüsseltes HTTP

Passwörter werden im Klartext übertragen.

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### HTTPS mit Caddy

Lassen Sie `listen` auf `127.0.0.1:18200`. Schreiben Sie in der Datei den Namen Ihres CM5 dorthin, wo `cm5.local` steht. Kopieren Sie `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` auf jedes Gerät und vertrauen Sie ihm. Hinter dem Proxy setzen Sie außerdem `trust_forwarded_for = true` (oder `login_ip_limit = 0`) in `server.cfg` und starten den Server neu.

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. Nächtliche Sicherungen (empfohlen)

Der Timer kopiert jede Nacht den Datenordner und behält 14 Kopien. Sie enthalten Passwort-Hashes und Tokens der Nodes: Halten Sie sie privat und kopieren Sie sie auf einen anderen Datenträger.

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

## 9. Maschinen, Stationen und Telefone

Folgen Sie [Der Server und seine Clients](../guides/SERVER_AND_CLIENTS_deu.md) (auf Englisch). Beginnen Sie mit einer `demo`-Maschine.

## 10. Aktualisierungen aus Studio (optional)

Der Helfer läuft als root, braucht Zugriff auf GitHub und installiert nur signierte Releases, wenn ein Administrator es verlangt. Siehe [UPDATING.md](../UPDATING.md).

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. Wenn das Programm des Releases nicht startet

Übersetzen Sie es auf dem CM5 aus dem Quellcode: die Repositorys EH3D-SERVER, EH3D-COMMON, EH3D-DRILLPRO, EH3D-ROUTEPRO und EH3D-CORE-LIBS nebeneinander, die Geschwister auf den Commits, die `.github/workflows/release-binaries.yml` der gewünschten Version nennt, dann `cargo build --release --features serial` in EH3D-SERVER. Installieren Sie `target/release/eh3d-server` anstelle des Programms aus dem Paket. Das wurde auf keinem CM5 ausprobiert.

## Wenn etwas fehlschlägt

| Was Sie sehen | Wo nachsehen |
|---|---|
| ``version `GLIBC_2.39' not found`` | der Rechner hat eine ältere glibc: Abschnitt 11 |
| `status=226/NAMESPACE` | einer der drei Ordner aus Abschnitt 4 fehlt |
| andere Rechner erhalten keine Antwort | `listen` steht noch auf `127.0.0.1:18200`: Abschnitt 7 |
| `403 https_required` | unverschlüsseltes HTTP von einer Adresse außerhalb eines privaten Netzes: HTTPS verwenden |
| alles andere | `journalctl -u eh3d-server` sagt, warum der Dienst beendet wurde |
