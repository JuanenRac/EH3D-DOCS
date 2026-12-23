# Tutoriel : le serveur sur un Raspberry Pi CM5

Vous installez EH3D-SERVER à partir d'une release publiée sur un CM5, comme service qui démarre avec l'ordinateur, avec son panneau web, ses sauvegardes et ses mises à jour.

*Traduction non relue par un locuteur natif.*

**Ce qui a été vérifié :** les étapes viennent du code, des fichiers de `deploy/` et de `docs/DEPLOY.md` d'EH3D-SERVER. La release 0.3.7 a été téléchargée sur un PC : ses signatures et son empreinte sont bonnes, et son contenu ainsi que les bibliothèques demandées par son programme ont été lus. **Aucune commande de cette page n'a été exécutée sur un CM5** et aucune machine n'a été branchée. Le serveur n'est pas un système de sécurité.

## Ce que cette page ignore

Le code et les fichiers de déploiement ne disent rien de la carte porteuse, de ses broches ou de son câblage, du stockage, de la préparation du système d'exploitation, du réseau (adresses, noms, Wi-Fi, pare-feu) ni de l'emplacement des machines. C'est à vous d'en décider. `cm5.local`, `CODE`, `NAME` et `A-LONG-PASSWORD` sont des valeurs à remplacer.

## 1. Vérifier l'ordinateur

`uname -m` doit répondre `aarch64` et `ldd --version` doit indiquer glibc **2.39 ou plus récente** : le programme de la release l'exige. Un système basé sur Debian 13 (trixie) en a une suffisante ; un système basé sur Debian 12 (bookworm) a la 2.36 et le programme n'y démarre pas. Compilez-le alors sur le CM5 (section 11). Les commandes supposent un système avec `systemd` et `apt`.

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. Télécharger la release

Écrivez dans `V` le numéro de la release la plus récente du serveur ([releases](https://github.com/JuanenRac/EH3D-SERVER/releases)) ; cette page a été écrite avec la 0.3.7. Exécutez les sections 2 à 4 dans le même terminal, qui conserve `V` et `P`.

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. Vérifier qui l'a faite

La ligne avec la clé est celle de [RELEASE_KEY.md](../RELEASE_KEY.md). Ne continuez que si les deux signatures répondent `Good "eh3d-release" signature`, si l'empreinte répond `OK` et si la fiche nomme `JuanenRac/EH3D-SERVER` et votre version. La dernière commande donne la clé à l'assistant de mise à jour de la section 10.

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. Installer le service

Les trois dossiers doivent exister avant le premier démarrage, y compris `/var/lib/eh3d-updates` si vous n'utilisez jamais les mises à jour : l'unité les déclare accessibles en écriture et `systemd` ne la démarre pas sans eux. `--check` lit les réglages sans démarrer. Le service tourne sous l'utilisateur `eh3d`, dans le groupe `dialout` pour les ports série ; si votre système n'a pas ce groupe, modifiez `SupplementaryGroups` dans l'unité. Le programme de la release est compilé avec la prise en charge du port série pour les contrôleurs GRBL.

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

## 5. Créer l'administrateur

Tant qu'il n'a aucun utilisateur, le serveur écrit un code de configuration dans son journal. Mettez-le à la place de `CODE`. Le mot de passe a au moins 8 caractères ; une commande contenant un mot de passe reste dans l'historique du shell. La dernière commande répond `ok`, ou `degraded` quand le dossier des données a un problème.

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Ajouter le panneau web (facultatif)

Écrivez dans `W` la release la plus récente d'[EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases) ; cette page a été écrite avec la 0.3.3. Studio se trouve ensuite à l'adresse du serveur.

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

## 7. Y accéder depuis d'autres ordinateurs

Après l'installation, seul le CM5 lui-même atteint le serveur (`127.0.0.1:18200`). Choisissez l'une des deux voies, après avoir créé l'administrateur. Gardez-le dans votre réseau ou un VPN et ne l'ouvrez pas à l'internet.

### HTTP non chiffré

Les mots de passe circulent en clair.

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### HTTPS avec Caddy

Laissez `listen` sur `127.0.0.1:18200`. Dans le fichier, écrivez le nom de votre CM5 à la place de `cm5.local`. Copiez `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` sur chaque appareil et approuvez-le. Derrière le proxy, mettez aussi `trust_forwarded_for = true` (ou `login_ip_limit = 0`) dans `server.cfg` et redémarrez le serveur.

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. Sauvegardes de nuit (recommandé)

La minuterie copie le dossier des données chaque nuit et garde 14 copies. Elles contiennent les empreintes des mots de passe et les jetons des nœuds : gardez-les privées et copiez-les sur un autre disque.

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

## 9. Machines, postes et téléphones

Suivez [Le serveur et ses clients](../guides/SERVER_AND_CLIENTS_fra.md) (en anglais). Commencez par une machine `demo`.

## 10. Mises à jour depuis Studio (facultatif)

L'assistant s'exécute en root, a besoin d'accéder à GitHub et n'installe que des releases signées, quand un administrateur le demande. Voir [UPDATING.md](../UPDATING.md).

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. Si le programme de la release ne démarre pas

Compilez-le sur le CM5 à partir des sources : les dépôts EH3D-SERVER, EH3D-COMMON, EH3D-DRILLPRO, EH3D-ROUTEPRO et EH3D-CORE-LIBS côte à côte, les dépôts voisins aux commits nommés dans `.github/workflows/release-binaries.yml` de la version voulue, puis `cargo build --release --features serial` dans EH3D-SERVER. Installez `target/release/eh3d-server` à la place du programme du paquet. Cela n'a pas été essayé sur un CM5.

## En cas d'échec

| Ce que vous voyez | Où regarder |
|---|---|
| ``version `GLIBC_2.39' not found`` | l'ordinateur a une glibc plus ancienne : section 11 |
| `status=226/NAMESPACE` | l'un des trois dossiers de la section 4 manque |
| les autres ordinateurs n'ont pas de réponse | `listen` est encore `127.0.0.1:18200` : section 7 |
| `403 https_required` | HTTP non chiffré depuis une adresse hors d'un réseau privé : utilisez HTTPS |
| tout le reste | `journalctl -u eh3d-server` dit pourquoi le service s'est arrêté |
