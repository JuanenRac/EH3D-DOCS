# Codes de sortie et dépannage

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

*Traduction non relue par un locuteur natif.*

## Codes de sortie des outils en ligne de commande

| Code | Signification |
|---|---|
| `0` | fait |
| `1` | pas fait : un contrôle a trouvé quelque chose ou n'a pas pu trancher, ou un fichier n'a pas pu être lu ou écrit |
| `2` | mauvais usage : une option ou une commande inconnue, ou quelque chose qui manque |
| `3` | fait avec des avertissements (par exemple `eh3d-camdebug`, ou un import de `phoenix` qui a laissé quelque chose de côté) |
| `10` | il y a quelque chose à faire (le programme de mise à jour : une mise à jour est disponible) |

Tous les programmes ne suivent pas encore le tableau ; [CONVENTIONS.md](../CONVENTIONS.md) liste les différences. **Lisez les dernières lignes de la sortie**, qui disent ce qui a échoué. Dans un script, traitez tout code autre que 0 (et 3, si les avertissements vous conviennent) comme un arrêt.

## Programmes

| Ce que vous voyez | Cause et que faire |
|---|---|
| Une compilation échoue parce qu'un dossier `EH3D-...` manque | Clonez ce dépôt à côté de celui-ci ([GETTING_STARTED.md](GETTING_STARTED_fra.md)) |
| Un fichier de perçage est refusé : pas de format de nombres | Le fichier ne dit pas comment ses nombres sont écrits. Vérifiez auprès du programme qui l'a fait et donnez `--drill-format` (`mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz`) ; un mauvais choix déplace les trous |
| Une erreur désigne une ligne d'un fichier de réglages | Une clé inconnue, répétée ou hors plage : corrigez cette ligne |
| `check` ou `simulate` se termine avec 1 mais ne liste aucun problème | Le résultat n'est pas concluant : une partie du fichier n'a pas pu être examinée |
| Le fichier de sortie existe déjà | Plusieurs programmes n'écrivent jamais par-dessus un fichier : choisissez un autre nom ou donnez l'option `--force` ou `--overwrite` si le programme l'a |
| Le travail s'exécute mais aucune machine ne bouge | Il n'y a pas de fichier de machine, ou `connection = demo` : c'est le simulateur |
| Des carrés vides à la place du texte chinois ou japonais | Installez une police CJK |
| Pas de fenêtre sous Linux | Une fenêtre exige X11 ou Wayland ; par SSH, utilisez la version `console` de DRILLPRO ou ROUTEPRO |
| Un projet dit qu'il est périmé | Le travail a changé après la création du résultat : refaites le résultat |

## Serveur

Les erreurs de l'API sont `{"error": "code", "detail": "..."}`.

| Ce que vous voyez | Cause et que faire |
|---|---|
| D'autres ordinateurs ne peuvent pas se connecter | Par défaut il n'écoute que sur cet ordinateur : voir `listen` et `network_open` |
| Il sort avec 1 au démarrage | Le port est pris ou le dossier de données ne peut pas être ouvert |
| Il sort avec 2 | Un réglage ou un fichier a échoué au contrôle : lancez `eh3d-server --check` |
| `403 https_required` | Le client n'est pas sur un réseau privé : utilisez le proxy HTTPS |
| `429 throttled` | Trop de mauvais mots de passe : attendez |
| `403 forbidden` / `forbidden_scope` | Le rôle est trop bas / le jeton n'a pas la portée |
| Un téléphone ou un nouveau navigateur ne peut pas démarrer un travail | Ce n'est pas un poste enregistré ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_fra.md)) |
| `409 machine_busy` | Un seul travail à la fois sur une machine |
| `422 wrong_machine` | Ce genre de travail ne peut pas aller vers ce genre de connexion |
| `409 question_changed` | Le travail demande maintenant autre chose : relisez et répondez à cela |
| `422 paths_changed` | Les réglages de la machine ont changé depuis la création du travail : regardez les nouveaux parcours et redémarrez |
| `422 no_work` | Tous les outils ou trous ont été laissés de côté |
| Un travail G-code sur une machine `grbl` échoue aussitôt | Le serveur a été compilé sans `--features serial` |
| Le `status` de `/api/v1/health` est `degraded` | Le disque n'accepte aucun fichier, ou un thread a échoué : lisez le journal et redémarrez |

Chaque code du serveur est listé dans `docs/error-codes.json` d'EH3D-SERVER, et les familles de codes de la suite dans [ERROR_CODES.md](../ERROR_CODES.md).

## Nœuds

| Ce que vous voyez | Cause et que faire |
|---|---|
| Le nœud refuse le contrôle | Aucun jeton configuré, ou un mauvais |
| Le panneau répond `409 machine_armed` | Un programme tient la machine : il n'enregistre pas les réglages tant qu'il ne l'a pas lâchée |
| Vous avez perdu le mot de passe | Maintenez BOOT huit secondes dans les trente premières après la mise sous tension : les réglages et les utilisateurs sont effacés (EH3D-NODE-BUNGARD) |
| Le nœud rouvre `EH3D-SETUP-...` | Il n'a pas obtenu d'adresse pendant un moment : reconfigurez le réseau |

Ceci vient de la documentation du firmware, qui n'a pas tourné sur une carte.

## Un téléchargement qui ne passe pas la vérification

Ne l'exécutez pas. Téléchargez-le de nouveau depuis la page des releases du dépôt et vérifiez la clé utilisée ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_fra.md)).

## Signaler un problème

Ouvrez un ticket dans le dépôt du programme avec la version, la commande, la sortie et un petit fichier inventé qui le montre. Ne collez ni vraies cartes, ni jetons, ni mots de passe. Signalez une vulnérabilité en privé (`SECURITY.md` du dépôt).
