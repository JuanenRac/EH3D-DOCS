# Fabrication : de la conception à l'usine et retour

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

Un projet `.eh3d` peut emporter ce qu'il faut à une autre personne pour fabriquer le produit, et rapporter ce qui a été fabriqué. Ce guide dit ce qui y entre, qui peut le voir et ce qui sort. Le travail avec toutes les commandes est dans le [tutoriel](../tutorials/TUTORIAL_FABRICATION_fra.md), avec un exemple inventé.

**Essayé sur ordinateur uniquement.** Aucune usine, aucun assembleur, programmateur de puces ni instrument n'a participé, et aucun lot réel n'est revenu. Le format est la version 1.1 de [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC). Les programmes décrits ici peuvent être plus récents que leur dernière version publiée : voyez le CHANGELOG de chacun.

## Les branches

| Branche | Contenu |
|---|---|
| `code` | les sources de chaque projet logiciel, la commande de compilation en texte, l'inventaire des licences |
| `firmware` | les images compilées avec taille, SHA-256 et adresse, les étapes de programmation, l'inventaire des licences |
| `assembly` | pièces, étapes de montage avec images, couples de serrage |
| `test` | le plan de test : étapes, instruments, limites, le firmware utilisé pour tester |
| `production` | lots et unités : numéros de série, ce qui a été programmé et mesuré, non-conformités |
| `product` | variantes, étiquettes, emballage, manuels, déclarations, pièces de rechange, adresse d'assistance |

Les autres branches du projet (carte, données de fabrication, placement, CAO, programmes machine) ne sont pas répétées ici. Rien d'une branche n'est compilé, exécuté ni programmé parce qu'un programme ouvre le fichier. Une limite du plan de test est une information : elle n'autorise ni tension ni mouvement.

## Où le faire

| Tâche | EH3D-STUDIO avec EH3D-SERVER | EH3D-SUITE-LAUNCHER (sans serveur) | `eh3d-project` d'EH3D-COMMON |
|---|---|---|---|
| Écrire les branches | formulaires pour `code`, `firmware`, `assembly`, `test`, `product` | les liste seulement | à partir d'un dossier par branche |
| Faire un paquet signé | oui ; la signature se fait avec `eh3d-project sign-request` | oui | oui |
| Chiffrer des branches avec un mot de passe | à la création du paquet | non | `encrypt-branch` |
| Importer les résultats d'un lot | oui, avec la clé publique de l'usine | oui | oui |
| Accepter des résultats sans signature vérifiée | non proposé | seulement avec une option désactivée par défaut | seulement avec `--accept-unsigned` |

Dans Studio, c'est la carte **Fabrication** de la page **Conception et fabrication**. Elle demande l'interrupteur `fabrication_enabled` du serveur, coupé tant qu'un administrateur ne l'active pas ; d'ici là le serveur répond `409 fabrication_off`. Les applications de téléphone et les écrans tactiles n'ont pas de section Fabrication.

## Qui voit quoi sur le serveur

| Action | Rôle minimal |
|---|---|
| Voir les branches, télécharger un de leurs fichiers, voir ce que contiendrait un paquet | observateur |
| Créer un fichier, écrire une branche, faire et signer un paquet, examiner et importer des résultats | opérateur |
| Le profil `developer`, ou un paquet avec des sources cochées | administrateur |
| Lire les sources, ou télécharger le fichier entier d'un projet qui en contient | administrateur |

Un jeton doit aussi avoir les portées `projects:read` ou `projects:write`, et la personne doit avoir accès au projet. Le lanceur et la ligne de commande n'ont pas de rôles : qui peut lire le fichier peut lire tout ce qui n'y est pas chiffré.

## Sources, secrets et licences

* **Les sources** sont `code`, la conception de `cad` et les originaux importés sous `origin/`. Elles ne sortent qu'avec le profil `developer`, ou quand une personne les coche à la main pour cette exportation.
* **Les secrets** sont refusés à l'écriture d'une branche et à la création d'un paquet : clés privées, mots de passe et jetons enregistrés. Un contrôle des noms et du texte ne trouve pas tous les secrets ; regardez la liste des fichiers avant l'envoi.
* **Licences :** `firmware` ne peut pas sortir sans son inventaire. Un composant copyleft ou de licence inconnue est nommé dans un avertissement. Le programme ne décide pas si vous devez offrir les sources.
* **Chiffrement :** les noms, les tailles et la liste des branches restent lisibles. Envoyez le mot de passe par une autre voie que le fichier. Le serveur ne chiffre pas `common`, `firmware` ni `production`.
* **Les données personnelles** sont interdites dans `production` : opérateurs et postes sont des codes. Une note est un texte libre : lisez celles que vous recevez.

## Le paquet pour l'usine

| Profil | Branches prises |
|---|---|
| `pcb-fab` | `manufacturing`, et `pcb` si vous l'ajoutez |
| `assembly` | `manufacturing`, `pnp`, `assembly`, et `pcb` si vous l'ajoutez |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` |
| `developer` | toutes les branches, sources comprises |
| `return` | seulement `production` (ce que renvoie l'usine) |

Un profil ne prend que les branches que le projet possède. Le paquet est un nouveau fichier ; le projet ne change pas. Il est montré avant d'être écrit et signé avec la clé Ed25519 du propriétaire, sur son ordinateur. La clé secrète n'est jamais envoyée au serveur et le navigateur ne la demande jamais. Donnez à l'usine la clé publique (le fichier `.pub`) par une autre voie que le paquet.

## Lots et résultats

L'usine renvoie un fichier par lot, signé avec sa propre clé. Le propriétaire l'importe : un lot d'un autre projet est refusé, un retour sans signature vérifiable avec la clé donnée est refusé, et un lot déjà présent avec un autre contenu n'est remplacé que si vous le demandez. L'importation retire la signature du projet : signez-le de nouveau.

## Ce que cela ne fait pas

Cela ne programme pas de puces, ne pilote pas d'instruments de test et ne vérifie pas que l'usine a fait ce que dit le plan. Les résultats de programmation sont ce que l'usine a écrit. Programmer par câble ne vérifie pas la signature d'une image, sauf si la puce le fait elle-même. Une signature dit qui a fait le fichier, pas que le produit est sûr ni conforme à une norme. Un exemple avec un firmware réel est le [pilote de fabrication d'EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_fra.md) ; son essai sur carte reste à faire.
