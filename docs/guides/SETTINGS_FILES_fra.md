# Où se trouvent les réglages

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*Traduction non relue par un locuteur natif.*

La plupart des fichiers sont de simples lignes `key = value`, avec `#` en début de commentaire. Dans la plupart des programmes, une clé inconnue ou une valeur hors plage est une erreur qui désigne la ligne ; les écrans des nœuds gardent au contraire la valeur sûre par défaut et disent quelle ligne ils n'ont pas pu utiliser. Une option de la ligne de commande l'emporte en général sur le fichier.

| Programme | Fichier ou emplacement | Comment voir toutes les clés |
|---|---|---|
| EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (comment la machine est atteinte, vitesses, rampes) | le fichier de machine : `%APPDATA%\EH3D\machine.cfg` (Windows), `~/.config/eh3d/machine.cfg` (Linux, macOS), ou `--connection FILE`. Sans le fichier par défaut, le travail tourne sur le simulateur | `machine.cfg.example` dans le paquet ; `docs/CONNECTION.md` d'EH3D-DRILLPRO |
| Configuration classique et tables d'outils | `DRILLPRO.DCF`, `DRILLPRO.DTD`, `ROUTEPRO.RCF`, `ROUTEPRO.RTD` dans le dossier `--data` | les fichiers du paquet |
| Format de nombres choisi pour les fichiers de perçage | `DRILLPRO.FMT` dans le dossier de données | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE` (`stencil.cfg`) | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`, `docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE` ; les profils d'imprimante sont des fichiers du même genre | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`, `phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | des fichiers dans `config/` (règles, profils d'export et autres) | la page de `docs/` de chaque fonction |
| EH3D-TOOL-MANAGER, EH3D-SUITE-LAUNCHER | `tools.cfg`, `launcher.cfg` | le fichier `.example` du paquet |
| EH3D-SERVER | `server.cfg` à côté, ou `--config FILE` ; les changements faits sur la page Security sont gardés dans `policy.json` du dossier de données et l'emportent sur le fichier | `server.cfg.example`, `docs/settings-contract.json` |
| EH3D-STUDIO | aucun fichier : langue, thème et rafraîchissement sont gardés dans le navigateur | ses Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | le README d'EH3D-UPDATER |
| Nœuds | un document en flash, modifié dans le panneau web du nœud | le README du nœud |
| Écrans tactiles | `hmi.cfg` dans la partition `config` du module | `hmi.cfg.example` |
| Applications de téléphone | dans l'application : adresse du serveur et connexion | - |

EH3D-CAM-DEBUGGER n'a pas de fichier de réglages propre hormis celui de la liaison avec le serveur ; ses limites sont des options de la ligne de commande.

## Clés de la liaison avec le serveur

Les programmes qui parlent au serveur utilisent `server_address` (`host:port` ; vide signifie désactivé), `server_token` et `server_machine`, dans leur propre fichier de réglages ou dans le fichier de machine. **Un fichier qui contient un jeton est un secret** : ne le partagez pas et ne le joignez pas à un rapport.
