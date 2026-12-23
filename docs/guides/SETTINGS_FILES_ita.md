# Dove sono le impostazioni

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*Traduzione non rivista da un madrelingua.*

La maggior parte dei file sono semplici righe `key = value`, con `#` che inizia un commento. Nella maggior parte dei programmi una chiave sconosciuta o un valore fuori intervallo è un errore che indica la riga; gli schermi dei nodi invece mantengono il valore sicuro predefinito e dicono quale riga non hanno potuto usare. Un'opzione della riga di comando di solito prevale sul file.

| Programma | File o posizione | Come vedere tutte le chiavi |
|---|---|---|
| EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (come si raggiunge la macchina, velocità, rampe) | il file macchina: `%APPDATA%\EH3D\machine.cfg` (Windows), `~/.config/eh3d/machine.cfg` (Linux, macOS), o `--connection FILE`. Senza il file predefinito il lavoro gira sul simulatore | `machine.cfg.example` nel pacchetto; `docs/CONNECTION.md` di EH3D-DRILLPRO |
| Configurazione classica e tabelle utensili | `DRILLPRO.DCF`, `DRILLPRO.DTD`, `ROUTEPRO.RCF`, `ROUTEPRO.RTD` nella cartella `--data` | i file nel pacchetto |
| Formato numerico scelto per i file di foratura | `DRILLPRO.FMT` nella cartella dati | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE` (`stencil.cfg`) | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`, `docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`; i profili delle stampanti sono file dello stesso tipo | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`, `phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | file in `config/` (regole, profili di esportazione e altri) | la pagina di `docs/` di ogni funzione |
| EH3D-TOOL-MANAGER, EH3D-SUITE-LAUNCHER | `tools.cfg`, `launcher.cfg` | il file `.example` nel pacchetto |
| EH3D-SERVER | `server.cfg` accanto, o `--config FILE`; le modifiche fatte nella pagina Security sono conservate in `policy.json` della cartella dati e prevalgono sul file | `server.cfg.example`, `docs/settings-contract.json` |
| EH3D-STUDIO | nessun file: lingua, tema e aggiornamento restano nel browser | le sue Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | il README di EH3D-UPDATER |
| Nodi | un documento in flash, modificato nel pannello web del nodo | il README del nodo |
| Schermi tattili | `hmi.cfg` nella partizione `config` del modulo | `hmi.cfg.example` |
| App del telefono | dentro l'app: indirizzo del server e accesso | - |

EH3D-CAM-DEBUGGER non ha un proprio file di impostazioni a parte quello del collegamento al server; i suoi limiti sono opzioni della riga di comando.

## Chiavi del collegamento al server

I programmi che parlano con il server usano `server_address` (`host:port`; vuoto significa disattivato), `server_token` e `server_machine`, nel proprio file di impostazioni o nel file macchina. **Un file che contiene un token è un segreto**: non condividetelo e non allegatelo a una segnalazione.
