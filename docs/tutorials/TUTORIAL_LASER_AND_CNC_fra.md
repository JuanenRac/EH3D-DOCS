# Tutoriel : une plaque au laser et à la CNC

Vous préparez la même petite plaque (avec un trou et un panneau) pour un laser avec EH3D-PHOENIX-LASER et pour une CNC avec EH3D-PHOENIX-CNC, en vérifiant chaque programme avant tout mouvement.

*Traduction sans relecture par un locuteur natif.*

**Ce qui a été vérifié :** chaque commande ci-dessous a été exécutée avec les paquets Windows publiés (PHOENIX-LASER 0.2.4, PHOENIX-CNC 0.3.3, CAM-DEBUGGER 0.1.5), sur des fichiers et des simulateurs. **Rien n'a été brûlé ni fraisé, et aucun contrôleur réel n'a été connecté**, y compris pour le mode laser `$32=1`.

## Avant de commencer

Téléchargez les paquets et vérifiez-les : [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_fra.md) (en anglais). Le paquet laser contient le dossier `examples` utilisé ici (`plate.svg`, `plate.dxf`, `plate.cfg`, `safety.cfg`) ; la partie CNC utilise aussi son `plate.dxf`. Lancez les commandes depuis le dossier qui contient `examples`, avec les programmes dans le `PATH` ou écrits avec leur chemin complet.

Un laser exige un capotage, des lunettes pour sa longueur d'onde, une aspiration et une personne qui surveille. Une CNC exige ses protections, son arrêt d'urgence et une pièce bien bridée. Aucun logiciel de la suite n'est un système de sécurité.

## Partie 1 : laser

### 1. Mode laser du contrôleur

Un contrôleur GRBL doit être en mode laser, `$32=1`, et `$30` doit être la pleine puissance du programme (1000 dans `plate.cfg`). Avec `$32=0`, le faisceau peut rester allumé tête immobile. Enregistrez la réponse du contrôleur à `$$` dans un fichier texte et vérifiez-la (rien n'est envoyé à la machine) :

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

Avec `$32=0`, la commande se termine par `1` et signale que le mode laser est désactivé. Réglez `$32=1` avec votre propre logiciel d'envoi ; `phoenix-laser grbl laser-mode on` ne peut le faire que sur un contrôleur à port réseau (`--address HOST:PORT --confirm-write --confirm-dangerous`) et n'a été essayé que sur un simulateur (`--simulator`).

### 2. Carrés d'essai sur une chute

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

Il écrit 12 carrés, puissances de 20 à 80 % contre 1000 à 3000 mm/min. Brûlez-les sur une chute de votre matière et reportez la puissance et la vitesse choisies dans les couches du fichier `.cfg`.

### 3. Créer le programme

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` dit ce que fait chaque couleur : ici le rouge est découpé à 90 % et 300 mm/min en deux passes, le bleu gravé à 25 %. `verify` se termine par `verdict: pass`.

Pourquoi `--origin 40,40` : sans lui, la compensation de saignée place la découpe à -0.1 mm, hors du plateau, et `safety.cfg` interdit aussi de brûler dans une zone de bride de 0 à 25 mm ; `verify` dit alors `verdict: FAIL` avec les raisons. Mettez votre plateau (`bed_x_mm`, `bed_y_mm`) et vos zones dans le fichier de réglages.

`plate.cfg` baisse Z de 0,1 mm à chaque passe de découpe (`focus_step = -0.1`). Retirez cette ligne si votre machine n'a pas d'axe Z piloté par logiciel.

### 4. Cadrer, puis brûler

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang fr
```

`frame.nc` parcourt le rectangle du travail laser éteint (38,2 x 23,2 mm en 39,9, 39,9). Lancez-le d'abord et regardez où va la tête. `checklist` affiche les étapes d'une première mise en route à cocher par une personne. Envoyez ensuite `plate.nc` avec le logiciel que vous utilisez pour votre contrôleur.

## Partie 2 : CNC

### 5. Un programme à partir du dessin

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` lit 3 trajets et écrit des coupes le long de ceux-ci, profondes de 1 mm en deux passes de 0,5 mm (`import_depth`, `import_pass`, `import_feed` dans les réglages de mouvement). La fraise suit la ligne elle-même : son rayon n'est pas compensé. `--report` se termine par `1` et avertit que l'on coupe **broche arrêtée** et que le programme n'a pas de fin.

### 6. Ajouter la broche et la fin

Ouvrez `part.nc` dans un éditeur de texte. Ajoutez ces deux lignes au début :

```text
M3 S10000
G4 P2
```

et ces deux à la fin :

```text
M5
M30
```

Enregistrez sous `part-run.nc`. Prenez la vitesse de broche adaptée à votre outil et à votre matière.

### 7. Le vérifier

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

Le rapport dit `Nothing looks wrong` et `eh3d-camdebug` dit `no findings` : 38 x 23 mm, Z de -1 à 5 mm. Ajoutez `--clamp X0,Y0,X1,Y1,HAUTEUR` pour chaque bride. Ces contrôles lisent le fichier ; ils ne connaissent ni votre brut ni votre outil.

### 8. L'essayer sur la machine simulée

```bash
phoenix-cnc part-run.nc
```

La fenêtre pilote une machine **simulée** tant qu'aucun port n'est donné. Appuyez sur **Démarrer** ; **Pause**, **Reprendre** et **Arrêter le programme** agissent sur l'exécution. Un contrôleur GRBL réel se choisit avec `--grbl PORT` (dans une version avec prise en charge série) et demande en plus `--start-real` avec `--start`. Tous les dialectes de contrôleur n'ont été essayés que sur des simulateurs. Avant la première coupe réelle : posez le zéro sans que l'outil touche la pièce (**Zéro XYZ**), faites un passage au-dessus du brut et gardez la main sur l'arrêt d'urgence.

## Le programme laser dans CAM-DEBUGGER

`eh3d-camdebug check plate.nc --laser --table 300,200` lit aussi un programme laser. À cause des pas en Z de `focus_step`, il signale des déplacements rapides sous la surface (Z = 0 est pris comme le dessus de la matière) : cela vient des pas de mise au point, jugez-le en connaissant votre zéro Z.
