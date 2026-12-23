# Impression 3D, laser et CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*Traduction non relue par un locuteur natif.*

**Rien sur cette page n'a tourné sur une vraie imprimante, un vrai laser ou une vraie CNC, et une personne a vu à l'écran les fenêtres des programmes PHOENIX, fonctionnant bien, sans les vérifier point par point.** Un fichier qui passe un contrôle du programme n'est pas pour autant un fichier sûr pour votre machine.

Exemples complets : [d'une pièce CAO à un fichier d'impression 3D](../tutorials/TUTORIAL_CAD_TO_3DP_fra.md) et [une plaque au laser et à la CNC](../tutorials/TUTORIAL_LASER_AND_CNC_fra.md).

## Impression 3D (EH3D-PHOENIX-3DP, `phoenix-3dp`)

Il lit STL, OBJ et 3MF, tranche avec un petit trancheur à lui et écrit du G-code pour les dialectes Marlin, Klipper, RepRapFirmware et Bambu. Les profils d'imprimante viennent de données publiques et aucun n'a été essayé sur une imprimante.

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

Une température ou une vitesse au-delà de ce que permet le profil est refusée, pas écrêtée. `--process draft|standard|fine|strong` choisit un procédé de départ et `--set "key=value;key=value"` change des réglages. Les liaisons avec les imprimantes (Moonraker, OctoPrint, Bambu) n'ont été essayées que contre des simulateurs, et la liaison directe avec une imprimante Bambu a tous ses ordres désactivés par défaut. Le serveur peut aussi surveiller des imprimantes **en lecture seule** ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_fra.md)).

## Laser (EH3D-PHOENIX-LASER, `phoenix-laser`)

Il grave des images et découpe ou remplit des dessins SVG, DXF et LBRN2.

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

Réglez la puissance, la vitesse, les passes et la largeur du faisceau de chaque couche dans le fichier de réglages (`docs/vector-settings.md` de ce dépôt) ; `verify` contrôle le programme par rapport aux limites que vous lui donnez. Faites d'abord la grille d'étalonnage sur une chute. Un laser exige une enceinte, les bonnes lunettes, une ventilation adaptée au matériau et une personne qui surveille ; certains matériaux dégagent des fumées toxiques et ne doivent pas être découpés. Aucun logiciel de la suite ne sait ce qui se trouve sous le faisceau.

## CNC (EH3D-PHOENIX-CNC, `phoenix-cnc`)

La fenêtre pilote par défaut une machine **simulée** : position, déplacement manuel, zéro, prise d'origine, un programme G-code avec pause et arrêt et son parcours dessiné sur la table.

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

La machine simulée n'accepte que les mouvements droits : les arcs, les cycles fixes et le palpage sont contrôlés et chronométrés sur le papier, et un programme qui en contient s'arrête à cette ligne sur le simulateur. Un port série n'est ouvert que pour GRBL, grblHAL ou Marlin ; tous n'ont été essayés que contre des simulateurs. L'arrêt d'urgence de la fenêtre n'est pas un circuit de sécurité.

### Vérifiez d'abord un programme (EH3D-CAM-DEBUGGER)

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

Il indique le temps (une borne supérieure), les mouvements rapides dans la matière, les mouvements hors de la table, les coupes broche arrêtée et les passages de la tête sur les brides. Il se termine avec 1 en cas d'alerte et avec 3 quand il n'y a que des avertissements.

## D'où viennent les dessins

EH3D-PHOENIX-CAD (`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`) fait des boîtiers et des pièces ; aucun autre programme de CAO n'a ouvert ses fichiers et rien n'a été imprimé ni usiné à partir d'eux. Voir `docs/EXPORT.md` de ce dépôt.
