# Nœuds, écrans tactiles et sécurité

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

*Traduction non relue par un locuteur natif.*

## La règle

**Aucun programme, nœud ou écran de la suite n'est un dispositif de sécurité.** L'arrêt d'urgence, les fins de course, les protections, l'enceinte et les verrouillages appartiennent à la machine et sont câblés pour fonctionner avec tous les ordinateurs et cartes éteints. Le logiciel essaie, en cas de défaillance, d'arrêter et de refuser, mais **rien de cela n'a été prouvé sur du matériel réel** : aucun firmware de la suite n'a été flashé ni exécuté sur une carte.

## Les cartes

| Carte | À quoi elle sert | État |
|---|---|---|
| EH3D-NODE-BUNGARD (ESP32-S3) | met sur le réseau le port RS-232 de l'unité de commande d'une Bungard CCD, lit ses voyants, pilote une broche | le firmware compile ; jamais exécuté sur une carte ; la carte porteuse est un dessin sur le papier |
| EH3D-NODE-BUNGARD-AUX (ESP32-S3) | sur la tête de perçage : hauteur de la table au laser, vitesse et température de la broche, caméra, anneau de LED, une sortie de protection | le firmware compile ; jamais exécuté ; aucun capteur n'a été lu |
| EH3D-NODE-BUNGARD-HMI, EH3D-NODE-HMI-GUI (écrans ESP32-P4) | panneau tactile à côté d'une machine | images compilées ; jamais exécutées sur un module ; pas encore de liaison directe avec une machine |
| EH3D-NODE-PNP-HEAD, EH3D-NODE-PNP-FEEDER | tête et chargeurs à bande d'une machine de placement | des règles et un simulateur ; images expérimentales publiées, **jamais exécutées sur une carte** |

## Ce que fait le nœud de la machine quand quelque chose tourne mal (testé sur ordinateur seulement)

* Sans le bon jeton il n'accepte rien qui bouge ; sans jeton configuré il refuse le contrôle.
* Les octets ne sont acceptés que pendant que la liaison est armée.
* Une liaison muette pendant 3 secondes (`idle_ms`) ou qui tombe : la file est vidée, les pilotes de moteur s'éteignent et la vitesse de broche passe à 0. Un interrupteur, désactivé par défaut, lui permet au contraire de finir le travail en file.
* Son panneau a un bouton d'arrêt pour les administrateurs.
* Il a une **entrée d'arrêt d'urgence physique, désactivée d'usine** (`machine.estop`) : tant qu'elle est désactivée, le nœud ne lit pas un bouton qui y est câblé. Activez-la avec `estop.enabled` (le panneau redemande le mot de passe), câblez le bouton en boucle normalement fermée vers la masse à travers une entrée protégée (`docs/WIRING.md`) et essayez-la, en appuyant puis en débranchant un fil (`docs/HARDWARE_CHECKLIST.md`). Elle arrête la broche et le mouvement par le firmware, elle ne remplace donc pas le circuit d'arrêt de la machine. Le nœud ne voit les fins de course qu'à travers les voyants.
* La liaison n'est pas chiffrée. Gardez les nœuds sur un réseau à eux.

Le nœud de la tête de perçage ouvre sa sortie de protection quand la broche est trop rapide ou trop chaude, et compte un capteur de température muet comme chaud. Cette sortie est un signal pour la ligne d'arrêt de l'unité de commande, pas son remplacement : câblez-la pour qu'un nœud mort arrête la broche.

Un nœud de placement passe dans un état sûr quand il n'entend plus le serveur et attend une personne.

## Première configuration d'un nœud (pas encore essayée sur une carte)

1. Téléchargez le `-complete.bin` de **votre carte** et vérifiez-le ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_fra.md)).
2. Flashez-le par câble : `python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`.
3. Rejoignez le Wi-Fi `EH3D-SETUP-xxxxxx` que le nœud ouvre. Son mot de passe est le code de configuration affiché sur la console USB du nœud.
4. Ouvrez `http://192.168.4.1/`, créez l'administrateur, puis réglez le réseau et, dans **Machine**, un jeton de 8 à 64 caractères.

C'est la procédure d'EH3D-NODE-BUNGARD (`docs/NODE_FIRMWARE.md`). Les autres nœuds ont leur propre `README.md` et `docs/`. Chaque dépôt de nœud a aussi `docs/USER_MANUAL.md` et `docs/WIRING_AND_FLASHING.md`, en huit langues ; le câblage de ce nœud est aussi dans `docs/WIRING.md`.

## Avant le premier travail sur une vraie machine

1. Lisez `docs/HARDWARE_CHECKLIST.md` de chaque carte utilisée, et celui d'EH3D-DRILLPRO pour la liaison série. Un test d'arrêt raté signifie : n'exécutez aucun travail.
2. Testez l'arrêt d'urgence de la machine avec tout branché, puis de nouveau avec l'ordinateur éteint.
3. Réglez les limites de course, de vitesse et de broche de votre machine, prudentes d'abord.
4. Déplacez chaque axe par petits pas sans foret dans la broche. Vérifiez le sens et la distance avec une règle.
5. Exécutez un travail à vide, au-dessus de la pièce, avant de couper.
6. Restez près de la machine, l'arrêt à portée de main, jusqu'à la fin.

## Des interrupteurs prudents exprès

Les interrupteurs de sécurité du serveur et les verrous des écrans (confirmation à l'écran, arrêt matériel maintenu, ordres vocaux désactivés) démarrent en position stricte. Une valeur fausse ou inconnue dans un fichier de réglages est refusée ou revient à la valeur sûre par défaut. En assouplir un est votre décision : lisez d'abord ce qu'il fait.
