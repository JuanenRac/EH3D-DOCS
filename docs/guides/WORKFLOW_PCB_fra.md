# D'une carte aux fichiers de machine

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*Traduction non relue par un locuteur natif.*

Les étapes ci-dessous enchaînent les programmes de la suite. Chaque commande vient de la documentation du programme lui-même, mais **la chaîne entière n'a jamais été exécutée de bout en bout, rien de ce qui serait fait ainsi n'a été fraisé, percé, découpé ou assemblé, et aucun autre outil n'a ouvert les fichiers Gerber et de perçage de PHOENIX-PCB.** Vérifiez chaque fichier avant l'étape suivante. Remplacez les noms en majuscules par les vôtres.

Un exemple complet avec une petite carte est dans le [tutoriel d'un PCB aux programmes Bungard](../tutorials/TUTORIAL_PCB_TO_BUNGARD_fra.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. La carte

EH3D-PHOENIX-PCB (`phoenix`) a son propre éditeur, lit les conceptions EAGLE et KiCad (lecteurs prototypes) et vérifie une carte. Ses tutoriels, dans les huit langues, sont dans `docs/tutorials/` de ce dépôt ; commencez par [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). Les cartes venant d'un autre outil de conception peuvent passer à l'étape 3 avec les fichiers Gerber et Excellon que cet outil écrit.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` écrit un fichier Gerber X2 par couche (`NN_<layer>.gbr`), `drill_pth.drl` et `drill_npth.drl`, `placement.csv`, `bom.csv` et `manifest.json` avec le SHA-256 de chaque fichier. Il relit les fichiers avant de les écrire et ne remplace jamais un fichier existant. Détails : `docs/EXPORT.md` de ce dépôt.

## 2. Regardez avant de couper

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Regardez l'image : dimensions en millimètres, trous à l'intérieur du cuivre, couches les unes sur les autres, faces en miroir.

## 3. Isolation du cuivre (EH3D-ISOCAM)

**Une seule origine pour tous les fichiers.** ISOCAM déplace un tracé (`.plt`) pour qu'aucune coordonnée ne soit négative et laisse le fichier de perçage où il est, et une carte issue de KiCad a en général des Y négatifs : le contour serait découpé décalé par rapport aux trous. Donnez les mêmes `--offset-x-mm` et `--offset-y-mm` à `isolate`, `drills` (étape 4) et `route` (étape 5), assez grands pour que toutes les coordonnées soient positives, et ajoutez `--hpgl-shift-negative no` à chaque tracé. Le [tutoriel](../tutorials/TUTORIAL_PCB_TO_BUNGARD_fra.md) calcule les valeurs pour sa carte.

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

La sortie est du G-code pour `.nc`, du HP-GL pour `.plt` et du DXF pour `.dxf`. Les diamètres d'outil, la profondeur, l'avance et la mise en miroir de la face inférieure sont des réglages : `eh3d-isocam config` affiche chacun avec sa valeur par défaut, et `--config FILE` ou une option du même nom le change. ISOCAM n'enlève pas le cuivre entre les parcours sauf si vous le demandez (`rubout-area`).

## 4. Perçage (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan` (comme `routepro-plan` plus bas) n'est pas dans les paquets des releases : lancez-le depuis une copie des sources avec `cargo run --release --bin drillpro-plan -- holes.ncd`. Il calcule le travail sur le papier avec les mêmes trous, outils et fichier de machine qu'un démarrage (`--data DIR` est le dossier avec la table d'outils et la configuration), et indique jusqu'où va chaque axe. Un fichier de perçage qui ne dit pas comment ses nombres sont écrits est refusé tant que vous n'avez pas choisi (`--drill-format`). Comparez le nombre de trous et la taille de l'encombrement avec la carte. Ouvrez ensuite le fichier dans `drillpro` ; sans fichier de machine, il tourne sur le simulateur.

## 5. Détourage du contour (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO lit le HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR` ; les autres commandes sont comptées et ignorées). La profondeur, les passes et les avances de chaque plume sont dans sa table d'outils. `eh3d-isocam route` a déjà décalé le contour vers l'extérieur du rayon de la fraise (`route_tool_mm`, 1 mm par défaut) : avec son tracé, ne mettez donc pas `cutter_mm` dans le fichier de machine, sinon ROUTEPRO décalerait le parcours une seconde fois et la carte sortirait plus grande. `cutter_mm` ne sert que pour un contour dessiné à sa taille réelle. EH3D-BUNGARD-GUI ouvre les fichiers de perçage et HP-GL, ainsi que les contours Gerber et DXF, et exécute les deux sortes de travaux.

## 6. Une table qui n'est pas plane

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` corrige Z avec une carte de hauteurs et refuse les arcs sauf si `--arcs cut` est donné. Les cartes faites jusqu'ici viennent d'un palpeur simulé (`eh3d-autolevel demo-map`) ; aucune table réelle n'a été mesurée.

## 7. Pochoir de pâte à braser (EH3D-STENCILCAM)

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` signale les ouvertures qui ne libéreraient pas la pâte. La sortie est du G-code pour un laser ou du HP-GL pour un traceur. La largeur de trait de coupe (kerf) de votre laser doit être mesurée et indiquée (`--kerf`). Aucun pochoir n'a été découpé.

## 8. Placement des composants (EH3D-PHOENIX-PNP)

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

Il lit les fichiers de positions de KiCad et les tables CSV ; lancez d'abord `parts` et vérifiez qu'il a compris le vôtre, y compris la rotation des composants de la face inférieure. La table des chargeurs, c'est vous qui l'écrivez (le dépôt contient des exemples). Tout tourne sur une machine simulée : le programme ne pilote aucune machine et n'a pas de caméra.

## Le même travail dans un seul projet

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` et `eh3d-stencilcam project convert FILE.eh3d` travaillent sur le travail contenu dans un projet `.eh3d`, gardent leurs résultats dans leur propre branche et signalent quand le travail a changé depuis ([PROJECT_FILE.md](../PROJECT_FILE.md)).
