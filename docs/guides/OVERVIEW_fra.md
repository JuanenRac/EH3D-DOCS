# Vue d'ensemble : quel programme fait quoi, et comment ils se relient

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*Traduction non relue par un locuteur natif.*

EH3D est un ensemble de programmes distincts pour un petit atelier. Chacun est utile seul ; ils échangent des **fichiers**, et les programmes qui pilotent des machines peuvent aussi envoyer leur travail à un unique **serveur**. Chaque dépôt se trouve à `https://github.com/JuanenRac/<name>` ; la liste complète avec les releases est dans la [carte de la suite](../SUITE_MAP.md). Rien ici n'a exécuté un travail sur une machine : voir [la première page des guides](README_fra.md).

## Selon ce que vous voulez faire

| Vous voulez | Programme | Commande ou fenêtre |
|---|---|---|
| dessiner un schéma et une carte | EH3D-PHOENIX-PCB | `phoenix` |
| dessiner un boîtier ou une pièce mécanique | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| regarder des fichiers Gerber et de perçage | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| fraiser le cuivre d'une carte (isolation) | EH3D-ISOCAM | `eh3d-isocam` |
| percer une carte sur une Bungard CCD | EH3D-DRILLPRO, ou EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| détourer une carte sur une Bungard CCD | EH3D-ROUTEPRO, ou EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| découper un pochoir de pâte à braser | EH3D-STENCILCAM | `eh3d-stencilcam` |
| planifier le placement des composants | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| imprimer en 3D | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| graver ou découper au laser | EH3D-PHOENIX-LASER | `phoenix-laser` |
| exécuter un programme G-code sur une CNC | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| corriger Z pour une table qui n'est pas plane | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| vérifier un programme G-code avant de l'exécuter | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| trouver des mires de repérage dans une image | EH3D-VISION-STUDIO | `eh3d-vision` |
| tenir une liste d'outils et de leur usure | EH3D-TOOL-MANAGER | `eh3d-tools` |
| lancer les programmes depuis un seul endroit | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

Les dépôts autour de l'outil de conception (le vérificateur, la simulation thermique, les profils de fabrication, l'historique de conception, le passeport de projet, la base de données de composants, la passerelle de laboratoire, l'explorateur de conceptions et le laboratoire de validation) sont des bibliothèques à leurs débuts avec une ligne de commande, essayées seulement sur des données créées par leurs propres tests. EH3D-HYDRA-BRIDGE est prévu : il a une proposition de contrat avec ses identités et pas encore d'adaptateur.

Les outils de planification `drillpro-plan` et `routepro-plan` se compilent depuis les sources ; les paquets des releases contiennent les programmes avec leurs écrans.

## Comment les pièces se relient

```text
 design                  CAM and checks                       machine
 ------                  --------------                       -------
 PHOENIX-PCB --Gerber--> ISOCAM, STENCILCAM, GERBERVIEWER
             --drill---> ISOCAM drills -> DRILLPRO ---------.
             --outline-> ISOCAM route  -> ROUTEPRO ---------+--> Bungard CCD (RS-232, USB, or NODE-BUNGARD)
             --positions-> PHOENIX-PNP                       |
 PHOENIX-CAD --STL-----> PHOENIX-3DP --G-code--> printer     |
             --DXF, SVG-> PHOENIX-LASER, PHOENIX-CNC         |
                                                             |
 DRILLPRO, ROUTEPRO, PHOENIX-CNC, PHOENIX-LASER, ... ---> EH3D-SERVER ---> nodes, GRBL controller, simulator
                                                             ^
                  STUDIO (web), ANDROID and IOS apps, touch screens
```

Les flèches montrent quel fichier ou message un programme produit pour un autre. Ce n'est pas une chaîne testée : aucune conception ne l'a parcourue en entier, et la lecture d'un fichier fait par un autre programme de la suite doit être vérifiée à chaque fois (ouvrez-le, comptez les trous, regardez le contour).

## Les trois façons de partager le travail entre programmes

1. **De simples fichiers** : Gerber, Excellon, HP-GL, DXF, SVG, STL, G-code, CSV.
2. **Le projet `.eh3d`** : un seul fichier avec une branche pour chaque programme ; un programme n'écrit que sa propre branche et signale quand ce qu'il a fait est périmé ([PROJECT_FILE.md](../PROJECT_FILE.md)).
3. **Le serveur** : les programmes envoient des travaux ou conservent des résultats sur EH3D-SERVER, que d'autres clients lisent ensuite ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_fra.md)). Chaque programme fonctionne sans lui.

## Qui peut atteindre une machine

Une machine est atteinte directement par un programme (port série ou nœud, indiqué dans son fichier de machine) ou par le serveur. Le panneau web, les applications de téléphone et les écrans tactiles ne parlent qu'au serveur. Sans aucune configuration, DRILLPRO, ROUTEPRO et BUNGARD-GUI tournent sur un **simulateur** et ne déplacent rien.
