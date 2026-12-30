# Installer une release et vérifier le téléchargement

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*Traduction non relue par un locuteur natif.*

## Ce que contient une release

| Fichier | Ce que c'est |
|---|---|
| le paquet | un programme (`.zip` pour Windows, `.tar.gz` pour Linux et macOS), une image de firmware (`.bin`), l'application Android (`.apk`), les pages de Studio ou une archive des sources |
| `<package>.sha256` | le SHA-256 de ce paquet : il montre que le fichier est arrivé entier |
| `<package>.sig` | une signature OpenSSH de ce paquet : elle montre qui l'a fait (l'application Android n'en a pas en propre, c'est le registre qui la signe) |
| `eh3d-release.json` | le registre : le dépôt, la version et chaque fichier avec son architecture, sa taille et son SHA-256 |
| `eh3d-release.json.sig` | la signature du registre |
| `SHA256SUMS` | dans beaucoup de releases, pas dans toutes : le SHA-256 des autres fichiers de la release en une seule liste |

Chaque paquet a son propre `.sha256`, et le registre les liste tous. `SHA256SUMS` n'est pas signé : comme un `.sha256`, il montre seulement qu'un fichier est arrivé entier, il ne remplace donc pas la vérification des signatures ci-dessous. Les releases publiées avant l'existence du registre n'ont que le `.sha256` et le `.sig` de chaque fichier.

## Quel paquet

| Vous avez | Prenez le fichier qui se termine par |
|---|---|
| Windows 64 bits (32 bits) | `windows-x86_64.zip` (`windows-x86.zip`) |
| Linux sur un PC | `linux-x86_64.tar.gz` |
| Linux sur un CM5 ou un autre ARM 64 bits | `linux-aarch64.tar.gz` (publié pour le serveur) |
| macOS sur Apple silicon (Intel) | `macos-arm64.tar.gz` (`macos-x86_64.tar.gz`) |
| un nœud ou un écran tactile | `-complete.bin` pour le premier flashage par câble, `-app.bin` pour une mise à jour depuis le panneau du nœud ; le nom dit aussi quelle carte (`s3-eth`, `s3-wifi`, `p4`) |

Tous les dépôts ne publient pas tous les systèmes. DRILLPRO et ROUTEPRO publient aussi des paquets `console` qui tournent dans un terminal.

## Vérifiez-le

1. Mettez le paquet et les quatre autres fichiers dans un dossier.
2. Enregistrez la clé publique des releases dans un fichier nommé `allowed_signers`. La ligne à enregistrer, et son empreinte, sont dans [RELEASE_KEY.md](../RELEASE_KEY.md). Prenez-la dans ce dépôt, pas dans le dossier téléchargé.
3. La manière facile, avec Python et `ssh-keygen`, depuis une copie de ce dépôt :

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS` (code de sortie 0) signifie que chaque fichier du dossier est garanti : il correspond à son `.sha256`, son `.sig` est une bonne signature de la clé et il concorde avec le registre signé. Un fichier que rien ne garantit (ajouté au dossier, ou un dossier à l'intérieur) est nommé et fait échouer la vérification. Un fichier que le registre nomme et qui n'est pas dans le dossier ne donne qu'un avertissement (`WARNING`) avec `--dir`, et fait échouer avec `--repo` et `--all`. Le code de sortie 1 signifie que quelque chose ne va pas et chaque ligne dit quoi ; 2 est un mauvais usage.

4. À la main, sous Linux ou macOS :

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

Sous Windows PowerShell, qui n'a pas la redirection `<` :

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

La réponse doit être `Good "eh3d-release" signature`. Ouvrez ensuite `eh3d-release.json` et vérifiez qu'il nomme le dépôt et la version voulus, et votre fichier avec son SHA-256. Si quelque chose ne concorde pas, n'exécutez pas le fichier.

La signature est vérifiée par vous, pas par le système d'exploitation : ce n'est pas un certificat de signature de code Windows ou macOS.

## Installez

Un programme de bureau n'a pas besoin d'installeur : décompressez l'archive dans un dossier à vous et lancez le programme qu'il contient. Gardez ensemble les fichiers du dossier (certains paquets portent à côté du programme une bibliothèque pour les fichiers PDF, des exemples de configuration ou des guides).

* **Serveur et panneau web** : [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_fra.md) et `docs/DEPLOY.md` d'EH3D-SERVER.
* **Application Android** : vérifiez le dossier comme ci-dessus, puis installez le `.apk` en autorisant l'installation depuis cette source. Une mise à jour ne s'installe par-dessus l'ancienne application que si les deux sont signées avec la même clé Android.
* **Application iPhone** : il n'y a pas de paquet à installer ; il faut la compiler sur un Mac avec Xcode, et elle n'a jamais été compilée ni exécutée en tant qu'application entière.
* **Firmware des nœuds** : [NODES_AND_SAFETY.md](NODES_AND_SAFETY_fra.md). Aucune image n'a tourné sur une carte.

## Mises à jour

La mise à jour du CM5, d'un PC de développement et de l'interface moderne est décrite dans [UPDATING.md](../UPDATING.md), et le travail depuis un dossier de releases sans GitHub dans [LOCAL_WORK.md](../LOCAL_WORK.md). Aucun de ces moyens n'a encore mis à jour une installation réelle.
