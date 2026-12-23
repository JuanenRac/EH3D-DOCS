# Tutoriel : d'un circuit imprimé aux programmes Bungard

Vous menez une petite carte (30 mm sur 20 mm, deux résistances, un via) du fichier de conception jusqu'aux fichiers que chargent EH3D-DRILLPRO et EH3D-ROUTEPRO : perçages, trajets d'isolation et contour.

*Traduction sans relecture par un locuteur natif.*

**Ce qui a été vérifié :** chaque commande ci-dessous a été exécutée avec les paquets Windows publiés (PHOENIX-PCB 0.3.0, GERBERVIEWER 0.1.6, ISOCAM 0.2.7, DRILLPRO 0.3.1, ROUTEPRO 0.2.8), et les trois fichiers ont été chargés dans les deux programmes Bungard sans machine. **Rien n'a été percé, fraisé ni découpé.** Aucun travail complet de la suite n'a tourné sur une machine Bungard.

## Avant de commencer

* Téléchargez les paquets et vérifiez-les : [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_fra.md) (en anglais). Lancez chaque programme depuis le dossier où vous l'avez décompressé ou donnez son chemin complet. Sous Windows PowerShell, un programme du dossier courant s'écrit `.\nom`.
* La carte d'exemple est `examples/tutorials/kicad/demo.kicad_pcb` du dépôt EH3D-PHOENIX-PCB, avec le fichier de règles `examples/tutorials/rules_relaxed.json`. Ils ne sont pas dans le paquet publié : prenez-les dans le dépôt. Les commandes supposent qu'ils sont dans votre dossier de travail.

## 1. Vérifier la carte et écrire les fichiers de fabrication

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` affiche `Confirmed: 0` et `Inconclusive: 0`. `export` écrit dix fichiers dans le nouveau dossier `fab`, dont `02_f_cu.gbr` (cuivre du dessus), `06_edge_cuts.gbr` (contour), `drill_pth.drl` (trous métallisés) et `manifest.json`.

## 2. Regarder avant de couper

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` indique que les trous sont dans le cuivre (avec une seule couche de cuivre il n'y a rien à aligner). N'ajoutez pas le contour à `check` : il compare les centres des couches, et un cuivre qui n'est pas au milieu de la carte le fait échouer. Ouvrez `view.svg` dans un navigateur et contrôlez la taille, les trous et les faces en miroir.

## 3. Une seule origine pour tous les fichiers

La carte exportée a des coordonnées Y négatives (de 0 à -20). Déplacez toutes les sorties d'ISOCAM de la même valeur, pour qu'elles soient positives et partagent l'origine :

```text
--offset-x-mm 5 --offset-y-mm 25
```

La carte va alors de X 5 à 35 mm et de Y 5 à 25 mm. Pour un tracé (`.plt`), ajoutez aussi `--hpgl-shift-negative no`. **Sans cela, ISOCAM décale le tracé de lui-même et il ne correspond plus au fichier de perçage.**

## 4. Trajets d'isolation

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` répond `the tool fits between every piece of copper`. Le résultat est un fichier HP-GL pour ROUTEPRO : 8 trajets, plume `SP1` pour la première passe et `SP2` pour la seconde. L'outil fait 0,2 mm (`fine_tool_mm`) ; `eh3d-isocam config` liste tous les réglages et leur valeur par défaut. Une couche du dessous doit être mise en miroir (réglage `mirror`) ; cet exemple n'a qu'une couche du dessus. Pour une machine à code G, écrivez `iso.nc` et vérifiez-le avec `eh3d-isocam simulate iso.nc`.

## 5. Trous et contour

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` contient 3 trous : `T1` (0,3 mm, le via) et `T2` (0,8 mm, deux pastilles). `outline.plt` est un trajet, déjà décalé vers l'extérieur du rayon d'une fraise de 1 mm (`route_tool_mm`). Ne mettez donc pas `cutter_mm` dans le fichier machine de ROUTEPRO : le trajet serait décalé deux fois.

## 6. Perçage : EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang fr
```

Sans fichier machine, le travail tourne sur le simulateur intégré. L'écran principal affiche `Total 00003`, le nom du fichier, X de 15.01 à 24.99 et Y de 13.00 à 15.01 mm. La lettre mise en évidence de chaque libellé actionne son bouton. Avant une vraie carte :

* **Décalage** (deux champs, et le bouton **Décal.** pour les fixer en déplaçant la tête) : où se trouve sur la table l'origine de vos fichiers. Le paquet commence à 2,50 mm.
* **Plaque** (sous Z) : épaisseur de la carte. Le paquet commence à 1,00 ; écrivez 1,60 pour une carte courante. **Fond** est la plaque martyre du dessous.
* **Outils** : la table des outils. La ligne `01` est le `T1` du fichier et la ligne `02` le `T2` ; les numéros ne sont pas des diamètres. Dans le paquet les deux lignes ont une **Course** (de combien la pointe dépasse la carte) de 0.0 : mettez ce que demandent vos forets et vérifiez **Avance** et **Broche**.
* **Config.** : les limites sont la taille réelle de votre table.
* **Démarrer** : le programme demande `Démarrer la broche ?` (**Attention!**) puis affiche **Changement d'outil** pour chaque outil. `Esc` ouvre **INTERROMPU / Et ensuite ?** avec **Cont.** et **Annuler**.

Le bouton **Charger** ouvre un autre fichier. `drillpro-console` dessine les mêmes écrans dans un terminal.

## 7. Isolation et contour : EH3D-ROUTEPRO

ROUTEPRO prend la profondeur de chaque plume dans sa table : la plume `SP1` coupe avec la ligne `01`. **Dans la table du paquet, les lignes 01 et 02 coupent à 1,8 mm en deux passes : avec cette table, l'isolation scierait la carte.** Faites un dossier avec sa propre copie de `ROUTEPRO.RTD` et `ROUTEPRO.RCF` pour l'isolation :

1. Copiez les deux fichiers dans un nouveau dossier `iso-tools`.
2. Dans `iso-tools/ROUTEPRO.RTD`, remplacez les lignes `01` et `02` par `0.1 01 0500 0200 60000` (profondeur, passes, avance, avance de plongée, broche) en gardant le numéro au début de chaque ligne. Ce sont des valeurs de départ pour un essai sur une chute, pas une recette éprouvée.

```bash
routepro iso.plt --data iso-tools --lang fr
routepro outline.plt --lang fr
```

Le premier écran affiche `Total 00008`, le second `Total 00001` avec X de 4.50 à 35.50 et Y de 4.50 à 25.50 mm : la carte agrandie du rayon de la fraise. Réglez **Décalage** et **Plaque** comme dans DRILLPRO, contrôlez **Outils** et appuyez sur **Démarrer**. Le contour utilise la ligne `01` de la table normale (1,8 mm, deux passes).

Un ordre raisonnable à la machine est perçage, isolation, contour, sans déplacer la carte entre les étapes.

## Avant une vraie machine

Les programmes démarrent sur un simulateur. Une vraie machine se choisit dans le fichier `machine.cfg` (copiez `machine.cfg.example`) et dès lors **Démarrer déplace la machine**. Lisez le `GUIDE_fra.txt` du paquet et [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_fra.md). Essayez d'abord sans outil dans la broche, la main près de l'interrupteur : les programmes ne sont pas un système de sécurité. Le protocole série a déplacé les axes d'une Bungard CCD MTC ; aucun travail de perçage ou de fraisage n'y a tourné.
