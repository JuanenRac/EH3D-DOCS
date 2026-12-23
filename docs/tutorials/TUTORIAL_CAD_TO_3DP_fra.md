# Tutoriel : d'une pièce CAO à un fichier d'impression 3D

Vous créez un boîtier électronique avec EH3D-PHOENIX-CAD, le divisez en un bac et un couvercle plat, puis les transformez en code G avec EH3D-PHOENIX-3DP.

*Traduction sans relecture par un locuteur natif.*

**Ce qui a été vérifié :** chaque commande ci-dessous a été exécutée avec les paquets Windows publiés (PHOENIX-CAD 0.2.2, PHOENIX-3DP 0.1.9). **Rien n'a été imprimé**, aucun profil d'imprimante n'a été essayé sur une imprimante, et aucun autre logiciel de CAO ni trancheur n'a ouvert les fichiers.

## Avant de commencer

Téléchargez les deux paquets et vérifiez-les : [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_fra.md) (en anglais). Lancez chaque programme depuis son dossier ou avec son chemin complet (sous Windows PowerShell, `.\nom`). Toutes les commandes acceptent `--lang en|es|de|fr|it|ja|zh|pt` ; on utilise ici `en` pour que les messages cités soient exacts.

## 1. Créer un projet

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

Les modèles sont `box`, `plate`, `frame` et `assembly`. Le boîtier mesure 104 x 64 x 35 mm à l'extérieur et 100 x 60 x 30 mm à l'intérieur, avec une prise USB, une aération, des coins arrondis, quatre entretoises et un couvercle. `check` liste chaque étape comme `valid` et indique `It fits` avec la place restant autour de la carte.

## 2. Changer une cote

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` et `width` sont les cotes intérieures en millimètres. Mettez les vôtres et relancez `check`. Le tutoriel garde 100 et 60.

## 3. Retirer l'étape du couvercle

Avec le couvercle, le STL exporté est **un seul corps fermé** : le couvercle est soudé au boîtier. Pour imprimer le bac ouvert, gardez une variante sans couvercle et appliquez-la :

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` enregistre le projet avec l'étape `lid` désactivée.

## 4. Exporter et couper en deux

La paroi supérieure commence à Z = 32 mm (2 mm de fond et 30 mm d'intérieur). Exportez le STL et coupez-le à cette hauteur :

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` mesure 104 x 64 x 32 mm et `lid-flat.stl` 104 x 64 x 3 mm ; les deux se terminent par `Printable: closed, wound the same way everywhere and holds volume`. **Le couvercle ainsi obtenu est une plaque nue : sans trous de vis ni lèvre de centrage.** Un fichier existant n'est écrasé qu'avec `--overwrite`.

Dans la fenêtre (`eh3d-phoenix-cad box.phoenixproj`), le même export se trouve dans le menu **Exporter**.

## 5. Choisir l'imprimante et vérifier la place

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

L'imprimante est un nom de la liste ; prenez la vôtre. `printers` signale les profils non vérifiés.

## 6. Trancher

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

Les procédés sont `draft`, `standard`, `fine` et `strong` ; `--set "key=value;key=value"` change des réglages isolés et `--filament ID` choisit un filament de la liste. Dans cet exemple le bac compte 160 couches et environ 3 h de temps estimé, le couvercle 15 couches et environ 1 h. Le temps est une estimation. Une température ou une vitesse au-dessus de la limite du profil est refusée, jamais abaissée ; `check-profile` indique les limites qu'il n'a pas pu vérifier faute de valeur du fabricant.

## Avant d'imprimer

Ouvrez le code G dans un visualiseur et regardez les premières couches, vérifiez les lignes de démarrage pour votre imprimante (`G28`, températures) et restez à côté au premier essai. Les pièces n'ont pas été imprimées : contrôlez l'ajustement de votre carte et du couvercle sur une première impression.
