# Le serveur et ses clients

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*Traduction non relue par un locuteur natif.*

EH3D-SERVER conserve les utilisateurs, les machines et les travaux, exécute les travaux sur les machines et dit à chaque client où ils en sont. Il est facultatif. **Il a été testé contre un simulateur ; aucune machine n'a été pilotée par lui, et il n'a pas été installé sur un vrai CM5 comme le décrivent ces pages.** Les documents de référence sont dans ce dépôt : `docs/DEPLOY.md` (installation), `docs/API.md` (comportement), `docs/openapi.yaml` (routes) et `docs/AUTH.md` (connexions).

## 1. Démarrez-le

Prenez le paquet de votre système ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_fra.md)) ou compilez-le à côté d'EH3D-DRILLPRO et EH3D-ROUTEPRO avec `cargo build --release`. Copiez `server.cfg.example` en `server.cfg` et lancez `eh3d-server`. Par défaut il écoute sur `127.0.0.1:18200` : **seul cet ordinateur peut l'atteindre**. `eh3d-server --check` vérifie les réglages sans démarrer.

Pour l'installer comme service sur un Raspberry Pi CM5 à partir d'une release, suivez [le serveur sur un CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_fra.md).

## 2. Créez l'administrateur

Tant que le serveur n'a aucun utilisateur, il affiche un code de configuration sur sa console.

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

Le panneau web (ci-dessous) fait de même depuis un formulaire. Rôles : un **viewer** lit ; un **operator** prépare aussi, démarre et confirme des travaux (arrêter une machine est ouvert à toute session, étape 5) ; un **administrator** gère aussi les utilisateurs, les jetons et les machines.

## 3. Ajoutez une machine

Une machine dit comment l'atteindre, avec `connection.kind` :

| Type | Ce que c'est | Travaux |
|---|---|---|
| `demo` | un simulateur | perçage, détourage, G-code |
| `node` | une Bungard CCD à travers EH3D-NODE-BUNGARD (adresse et jeton du nœud) | perçage, détourage |
| `grbl` | un contrôleur GRBL sur un port série de l'ordinateur du serveur ; exige un serveur compilé avec `--features serial` (les paquets des releases le sont) | G-code |

Commencez avec `demo`. Un travail est d'abord gardé **ready** (prêt) ; il ne démarre jamais seul. Quand il attend une réponse (un changement d'outil, une confirmation avant la mise en marche de la broche ou du laser), quelqu'un répond.

## 4. Le panneau web (EH3D-STUDIO)

Décompressez le paquet de Studio dans un dossier, mettez ce dossier dans `studio_dir` de `server.cfg` et redémarrez. Ouvrez l'adresse du serveur dans un navigateur (`http://127.0.0.1:18200/`).

## 5. Postes : qui peut démarrer une machine

Avec `auth_start_needs_station` activé (par défaut), seule une session ouverte sur un **poste enregistré** démarre, confirme, reprend ou autorise un travail d'une machine qui bouge ; toute autre session est traitée comme un téléphone. Un administrateur enregistre un poste dans la carte Stations de la page Security de Studio (ou avec `POST /api/v1/auth/stations`) ; sa clé, qui commence par `eh3dst_`, n'est montrée qu'une fois. **Toute session peut arrêter une machine**, quels que soient son rôle ou son poste. Les applications mobiles proposent elles aussi l'arrêt à toute session : le bouton qui arrête toutes les machines et l'arrêt d'une machine ou de son travail. La seule exception est une machine d'un greffon sans route d'arrêt propre, dont seul un opérateur peut annuler le travail ; l'application renvoie alors le lecteur à l'arrêt de toutes les machines.

## 6. Les programmes de l'ordinateur

Créez un jeton pour chaque programme (`POST /api/v1/tokens` ; montré une fois ; il dure 90 jours sauf indication contraire). Un programme qui démarre des travaux de machine a besoin de la portée `jobs:start` nommément.

Dans DRILLPRO, ROUTEPRO et BUNGARD-GUI, écrivez dans le fichier de machine :

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

Les autres programmes (ISOCAM, STENCILCAM, AUTOLEVEL, CAM-DEBUGGER, programmes PHOENIX) ont leurs propres réglages `server_address`, `server_token` et `server_machine`, surtout pour conserver des résultats sur le serveur ou envoyer des travaux. Leurs README listent les réglages.

## 7. Téléphones et écrans tactiles

* **EH3D-ANDROID-CONTROL** : saisissez l'adresse du serveur et le port 18200, puis connectez-vous. Il montre les machines et les travaux, arrête un travail (demandé deux fois), prépare des travaux et répond aux questions. Une version précoce a été installée et essayée sur un téléphone ; aucune version n'a été essayée contre un vrai serveur.
* **EH3D-IOS-CONTROL** : les mêmes règles, portées ; l'application n'a été ni compilée ni exécutée.
* **EH3D-NODE-BUNGARD-HMI et EH3D-NODE-HMI-GUI** : des écrans tactiles qui sont des clients du serveur ; leur firmware n'a pas tourné sur un module.

Par défaut, les téléphones ne peuvent pas démarrer une machine (étape 5).

## 8. L'atteindre depuis d'autres ordinateurs

Mettez `listen = 0.0.0.0:18200` ou activez `network_open`, après avoir créé l'administrateur depuis l'ordinateur du serveur. Le serveur ne fait pas HTTPS lui-même : placez un proxy devant (`docs/DEPLOY.md` d'EH3D-SERVER, section HTTPS) et gardez-le dans votre propre réseau ou un VPN. Sans HTTPS, les mots de passe circulent en clair. Ne l'ouvrez pas à internet.

## 9. Options, toutes désactivées par défaut

Surveiller des imprimantes 3D en lecture seule (`printers_enabled`), les nœuds de placement de composants (`pnp_nodes_enabled`), les mises à jour depuis Studio (`updates_dir`), l'annonce du serveur sur le réseau (`mdns_announce`). `server.cfg.example` décrit chaque clé, et Studio les affiche avec leur risque. Sauvegardez `data_dir` : c'est toute la mémoire du serveur.
