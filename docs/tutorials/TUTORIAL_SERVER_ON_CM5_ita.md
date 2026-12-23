# Tutorial: il server su un Raspberry Pi CM5

Installerete EH3D-SERVER da una release pubblicata su un CM5, come servizio che parte con il computer, con pannello web, copie di sicurezza e aggiornamenti.

*Traduzione non rivista da un madrelingua.*

**Che cosa è stato verificato:** i passi vengono dal codice, dai file di `deploy/` e da `docs/DEPLOY.md` di EH3D-SERVER. La release 0.3.7 è stata scaricata su un PC: firme e somma di controllo sono corrette, e sono stati letti il contenuto e le librerie richieste dal programma. **Nessun comando di questa pagina è stato eseguito su un CM5** e non è stata collegata alcuna macchina. Il server non è un sistema di sicurezza.

## Ciò che questa pagina non sa

Il codice e i file di installazione non dicono nulla della scheda portante, dei suoi pin o cablaggi, della memoria, della preparazione del sistema operativo, della rete (indirizzi, nomi, Wi-Fi, firewall) né della posizione delle macchine. Lo decidete voi. `cm5.local`, `CODE`, `NAME` e `A-LONG-PASSWORD` sono segnaposto.

## 1. Controllare il computer

`uname -m` deve rispondere `aarch64` e `ldd --version` deve mostrare glibc **2.39 o successiva**: il programma della release la richiede. Un sistema basato su Debian 13 (trixie) ne ha una sufficiente; uno basato su Debian 12 (bookworm) ha la 2.36 e il programma non vi parte. In quel caso compilatelo sul CM5 (sezione 11). I comandi valgono per un sistema con `systemd` e `apt`.

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. Scaricare la release

Scrivete in `V` il numero della release più recente del server ([release](https://github.com/JuanenRac/EH3D-SERVER/releases)); questa pagina è stata scritta con la 0.3.7. Eseguite le sezioni da 2 a 4 nello stesso terminale, che conserva `V` e `P`.

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. Controllare chi l'ha fatta

La riga con la chiave è quella di [RELEASE_KEY.md](../RELEASE_KEY.md). Proseguite solo se le due firme dicono `Good "eh3d-release" signature`, la somma dice `OK` e la scheda nomina `JuanenRac/EH3D-SERVER` e la vostra versione. L'ultimo comando consegna la chiave all'assistente di aggiornamento della sezione 10.

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. Installare il servizio

Le tre cartelle devono esistere prima del primo avvio, anche `/var/lib/eh3d-updates` se non userete mai gli aggiornamenti: l'unità le dichiara scrivibili e `systemd` non la avvia senza di esse. `--check` legge le impostazioni senza avviare. Il servizio gira come utente `eh3d`, nel gruppo `dialout` per le porte seriali; se il sistema non ha quel gruppo, cambiate `SupplementaryGroups` nell'unità. Il programma della release è compilato con il supporto della porta seriale per i controllori GRBL.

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

## 5. Creare l'amministratore

Finché non ha utenti, il server scrive un codice di configurazione nel suo registro. Mettetelo al posto di `CODE`. La password ha almeno 8 caratteri; un comando con password resta nella cronologia della shell. L'ultimo comando risponde `ok`, o `degraded` quando la cartella dei dati ha un problema.

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Aggiungere il pannello web (facoltativo)

Scrivete in `W` la release più recente di [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases); questa pagina è stata scritta con la 0.3.3. Studio si trova poi all'indirizzo del server.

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

## 7. Raggiungerlo da altri computer

Dopo l'installazione solo il CM5 stesso raggiunge il server (`127.0.0.1:18200`). Scegliete uno dei due modi, dopo aver creato l'amministratore. Tenetelo nella vostra rete o in una VPN e non apritelo a internet.

### HTTP non cifrato

Le password viaggiano in chiaro.

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### HTTPS con Caddy

Lasciate `listen` su `127.0.0.1:18200`. Nel file scrivete il nome del vostro CM5 al posto di `cm5.local`. Copiate `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` su ogni dispositivo e consideratelo attendibile. Dietro il proxy impostate anche `trust_forwarded_for = true` (oppure `login_ip_limit = 0`) in `server.cfg` e riavviate il server.

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. Copie notturne (consigliato)

Il timer copia la cartella dei dati ogni notte e conserva 14 copie. Contengono gli hash delle password e i token dei nodi: tenetele private e copiatele su un altro disco.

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

## 9. Macchine, postazioni e telefoni

Seguite [Il server e i suoi client](../guides/SERVER_AND_CLIENTS_ita.md) (in inglese). Cominciate con una macchina `demo`.

## 10. Aggiornamenti da Studio (facoltativo)

L'assistente gira come root, richiede l'accesso a GitHub e installa solo release firmate, quando un amministratore lo chiede. Vedere [UPDATING.md](../UPDATING.md).

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. Se il programma della release non parte

Compilatelo sul CM5 dai sorgenti: i repository EH3D-SERVER, EH3D-COMMON, EH3D-DRILLPRO, EH3D-ROUTEPRO e EH3D-CORE-LIBS uno accanto all'altro, quelli vicini ai commit indicati in `.github/workflows/release-binaries.yml` della versione voluta, poi `cargo build --release --features serial` in EH3D-SERVER. Installate `target/release/eh3d-server` al posto del programma del pacchetto. Non è stato provato su un CM5.

## Se qualcosa non va

| Che cosa vedete | Che cosa controllare |
|---|---|
| ``version `GLIBC_2.39' not found`` | il computer ha una glibc più vecchia: sezione 11 |
| `status=226/NAMESPACE` | manca una delle tre cartelle della sezione 4 |
| gli altri computer non ricevono risposta | `listen` è ancora `127.0.0.1:18200`: sezione 7 |
| `403 https_required` | HTTP non cifrato da un indirizzo fuori da una rete privata: usate HTTPS |
| qualsiasi altra cosa | `journalctl -u eh3d-server` dice perché il servizio si è fermato |
