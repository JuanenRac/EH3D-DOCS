# Tutoriel : de la conception à l'usine et retour

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

Vous prenez un produit inventé, un petit panneau indicateur, mettez dans un fichier `.eh3d` ce qu'il faut à une usine, faites le paquet signé, jouez le rôle de l'usine et importez ce qui revient. Lisez d'abord le [guide de fabrication](../guides/FABRICATION_fra.md).

**Ce qui a été vérifié :** les étapes ont été exécutées sur un ordinateur avec `eh3d-project` compilé depuis la branche principale d'EH3D-COMMON, sur l'exemple du dossier [fabrication_example](fabrication_example/), et `validate.py` d'EH3D-SPEC accepte les trois paquets qui s'y trouvent. **Aucune usine, puce, programmateur ni instrument n'a participé. Le lot qui revient est inventé.** L'image firmware n'est pas un programme.

## Avant de commencer

Il vous faut git, Rust et Python 3.12 ou plus récent. La dernière version publiée d'EH3D-COMMON peut être plus ancienne que ces commandes : compilez le programme depuis la branche principale.

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

Le programme se trouve alors dans `EH3D-COMMON/target/release` (ou dans votre dossier target partagé). Copiez les dossiers `code`, `firmware`, `assembly`, `test`, `product` et `factory` de `fabrication_example` dans un nouveau dossier vide à côté d'`EH3D-SPEC`, et travaillez là. Les clés et paquets restent dans ce dossier ; ne publiez pas les fichiers `.key`.

## 1. Créer le projet

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

`validate` se termine sans erreur. `list` montre les cinq branches. Regardez `firmware/firmware.json` : il nomme l'image avec sa taille et son SHA-256, et son étape `fuse` est marquée irréversible ; un programme qui programme des puces doit donc demander à une personne pour chaque unité.

## 2. Faire le paquet pour l'usine

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` demande un mot de passe pour la clé. Le premier `export` montre seulement les fichiers qui sortiraient et se termine avec le code 3 ; rien n'est écrit. Lisez la liste : le profil `ems` prend `firmware`, `assembly`, `test` et `product`, et pas `code`. Il signale que `example-bootloader` est copyleft : c'est à vous de décider si vous devez en offrir les sources. Envoyez `factory.eh3d` à l'usine et `owner.key.pub` par une autre voie.

## 3. À l'usine

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

L'usine vérifie d'abord votre signature, puis extrait les images et le plan de test. Écrivez l'identifiant que `info` affiche entre parenthèses sur la première ligne dans `factory/lots/lot-001/lot.json`, à la place de `@PROJECT_ID@`. `units.jsonl` et `issues.jsonl` contiennent les résultats inventés : une unité réussit et une échoue.

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

L'usine signe avec sa propre clé et renvoie `return.eh3d` et `factory.key.pub`. Le retour contient `production` et rien de votre conception.

## 4. Importer les résultats

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

La première commande montre le lot, ses unités, la signature et la note du défaut, et se termine avec le code 3. La seconde importe. Sans `--pubkey`, rien n'est importé. N'utilisez pas `--accept-unsigned` avec de vrais résultats. L'importation retire une signature du projet : signez-le de nouveau.

## La même chose avec une fenêtre ou un serveur

Dans EH3D-STUDIO, avec `fabrication_enabled` activé dans EH3D-SERVER, ouvrez **Conception et fabrication** puis la carte **Fabrication** : choisissez le fichier d'un projet, modifiez les branches et exportez le paquet. Studio enregistre la demande du serveur sous `prepare.json` et vous la signez sur votre ordinateur :

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

Rendez ensuite `sign.json` à Studio, qui télécharge le paquet signé. Voyez [signer un paquet préparé](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md). Sans serveur, EH3D-SUITE-LAUNCHER fait de même avec sa fenêtre ou sa ligne de commande (il ne modifie pas les branches) :

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## Ce que cela ne prouve pas

Un fichier valide n'est pas un bon produit. Les contrôles prouvent que les fichiers sont arrivés tels qu'écrits et signés avec la clé donnée. Rien ici ne programme une puce ni n'applique une limite du plan de test. Un exemple réel sur firmware, pas encore essayé sur carte, est le [pilote d'EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_fra.md).
