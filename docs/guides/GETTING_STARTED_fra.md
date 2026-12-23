# Premiers pas, sans machine

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*Traduction non relue par un locuteur natif.*

Cette page mène un ordinateur de rien à un premier résultat. Rien ici ne déplace une machine.

## 1. Choisissez comment obtenir un programme

* **Un paquet de release** (aucun compilateur nécessaire) : téléchargez-le, vérifiez-le et décompressez-le : [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_fra.md).
* **Depuis les sources** : il vous faut Git et une chaîne d'outils Rust stable (le README de chaque dépôt indique la plus ancienne version qui fonctionne). Clonez les dépôts **côte à côte dans un même dossier**, car plusieurs prennent du code chez leurs voisins par leur chemin. EH3D-COMMON et EH3D-CORE-LIBS sont les voisins habituels ; ISOCAM a besoin de GERBERVIEWER, ROUTEPRO de DRILLPRO, le serveur de DRILLPRO et ROUTEPRO, et BUNGARD-GUI de COMMON, DRILLPRO et ROUTEPRO.

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO` (lancé dans ce dépôt) liste et clone ce dont un dépôt a besoin ; il n'a été essayé que sur des dépôts de test.

## 2. Regardez un fichier de carte

Dans EH3D-GERBERVIEWER :

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` s'ouvre dans n'importe quel navigateur web. Avec un paquet de release, remplacez `cargo run --release --` par `eh3d-gerberview`.

## 3. Créez des parcours d'isolation

Dans EH3D-ISOCAM :

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` se termine avec le code 1 quand il trouve un endroit où l'outil ne passe pas, et aussi quand il n'a pas pu examiner une partie de la couche.

## 4. Lancez le programme de perçage sur son simulateur

Dans EH3D-DRILLPRO, lancez `run.bat` (Windows) ou `./run.sh` (Linux, macOS). Sans fichier de machine, le travail s'exécute sur le simulateur intégré. Les écrans classiques utilisent `Alt` plus la lettre mise en évidence pour ouvrir un menu ; `Esc` revient en arrière.

## 5. Ouvrez une fenêtre

Les programmes compilés avec leur fenêtre l'ouvrent quand on les lance sans argument (depuis les sources : `cargo run --release --features gui`, ou le nom du programme à fenêtre que donne le README). Une personne a vu à l'écran, fonctionnant bien, les fenêtres d'EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (pas son changement de sécurité le plus récent), EH3D-SUITE-LAUNCHER, EH3D-STUDIO et les programmes PHOENIX (PCB, PNP, CAD, CNC, LASER et 3DP) ; celles des autres programmes n'ont pas été regardées sur un écran. Voir une fenêtre ne dit rien du matériel : aucune machine, caméra ou imprimante n'a été utilisée. Attendez-vous à des aspérités. Les langues sont l'anglais, l'espagnol, l'allemand, le français, l'italien, le japonais, le chinois et le portugais européen. Le chinois et le japonais exigent une police CJK sur le système.

## 6. Essayez le serveur avec une machine simulée

Suivez [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_fra.md) : une machine avec la connexion `demo` est un simulateur.

## Avant de brancher une vraie machine

Lisez [NODES_AND_SAFETY.md](NODES_AND_SAFETY_fra.md). Commencez ensuite avec l'arrêt d'urgence de la machine à portée de main, la broche sans foret et rien sur la table.
