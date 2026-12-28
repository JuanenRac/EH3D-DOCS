# Guides de l'utilisateur

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*Traduction non relue par un locuteur natif.*

Des guides pour qui veut utiliser la suite. Les pages de référence un niveau plus haut ([SUITE_MAP.md](../SUITE_MAP.md), [CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md), [ARCHITECTURE.md](../ARCHITECTURE.md)) décrivent ce qui existe ; ceux-ci disent comment s'en servir. Chaque guide existe aussi en anglais, espagnol, allemand, italien, japonais, chinois et portugais européen (liens en haut de chaque page) ; les traductions n'ont pas été relues par un locuteur natif.

| Guide | À lire pour |
|---|---|
| [OVERVIEW.md](OVERVIEW_fra.md) | savoir quel programme fait quoi et comment ils se relient |
| [GETTING_STARTED.md](GETTING_STARTED_fra.md) | essayer la suite sur un ordinateur, sans machine |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_fra.md) | télécharger une release et vérifier qui l'a faite |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_fra.md) | passer d'une carte aux fichiers Gerber, de perçage, d'isolation, de détourage, de pochoir et de placement |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_fra.md) | travailler avec une imprimante 3D, un laser ou une CNC |
| [FABRICATION_fra.md](FABRICATION_fra.md) | envoyer une conception à une usine, savoir qui peut la lire et recevoir les résultats |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_fra.md) | faire tourner le serveur et se connecter depuis le web, les programmes et les téléphones |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_fra.md) | savoir ce que font les cartes et de quoi aucun logiciel de la suite ne vous protège |
| [SETTINGS_FILES.md](SETTINGS_FILES_fra.md) | trouver le fichier qui contient un réglage |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_fra.md) | comprendre un code de sortie ou un refus |

Les travaux pas à pas avec toutes les commandes sont dans les [tutoriels](../tutorials/README_fra.md), dont [le serveur sur un Raspberry Pi CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_fra.md).

Les mots de la suite sont dans le [glossaire](../GLOSSARY.md) (en anglais).

## À lire avant que quoi que ce soit ne bouge

**La suite a été testée sur des ordinateurs, pas sur des machines.** La seule exception est le protocole série d'EH3D-DRILLPRO, qui a déplacé les axes d'une Bungard CCD MTC (la prise de référence et les mouvements de chaque axe). Aucun travail complet n'a été exécuté sur une machine. Aucun firmware de nœud ou d'écran tactile n'a tourné sur une carte. Aucun laser n'a brûlé, aucune imprimante n'a imprimé et aucune carte n'a été fraisée avec un fichier de la suite. Une personne a vu à l'écran, fonctionnant bien, les fenêtres d'EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (pas son changement de sécurité le plus récent), EH3D-SUITE-LAUNCHER, EH3D-STUDIO et les programmes PHOENIX (PCB, PNP, CAD, CNC, LASER et 3DP) ; celles des autres programmes n'ont pas été regardées sur un écran. Voir une fenêtre ne dit rien du matériel : aucune machine, caméra ou imprimante n'a été utilisée. Quand un guide dit qu'une chose fonctionne, cela signifie que les tests de son dépôt passent.

Un programme de la suite n'est jamais un système de sécurité. Gardez l'arrêt d'urgence, les fins de course et les protections de la machine et de son contrôleur, et restez près de la machine.
