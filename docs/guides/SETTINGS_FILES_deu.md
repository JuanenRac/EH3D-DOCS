# Wo die Einstellungen stehen

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

Die meisten Dateien sind einfache Zeilen `key = value`, wobei `#` einen Kommentar beginnt. In den meisten Programmen ist ein unbekannter Schlüssel oder ein Wert außerhalb des Bereichs ein Fehler, der die Zeile nennt; die Bildschirme der Knoten behalten stattdessen die sichere Vorgabe und sagen, welche Zeile sie nicht verwenden konnten. Eine Option der Kommandozeile hat meist Vorrang vor der Datei.

| Programm | Datei oder Ort | Wie man alle Schlüssel sieht |
|---|---|---|
| EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (wie die Maschine erreicht wird, Geschwindigkeiten, Rampen) | die Maschinendatei: `%APPDATA%\EH3D\machine.cfg` (Windows), `~/.config/eh3d/machine.cfg` (Linux, macOS) oder `--connection FILE`. Ohne die Vorgabedatei läuft der Auftrag auf dem Simulator | `machine.cfg.example` im Paket; `docs/CONNECTION.md` von EH3D-DRILLPRO |
| Klassische Konfiguration und Werkzeugtabellen | `DRILLPRO.DCF`, `DRILLPRO.DTD`, `ROUTEPRO.RCF`, `ROUTEPRO.RTD` im Ordner `--data` | die Dateien im Paket |
| Gewähltes Zahlenformat der Bohrdateien | `DRILLPRO.FMT` im Datenordner | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE` (`stencil.cfg`) | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`, `docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`; Druckerprofile sind Dateien derselben Art | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`, `phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | Dateien in `config/` (Regeln, Exportprofile und andere) | die `docs/`-Seite jeder Funktion |
| EH3D-TOOL-MANAGER, EH3D-SUITE-LAUNCHER | `tools.cfg`, `launcher.cfg` | die `.example`-Datei im Paket |
| EH3D-SERVER | `server.cfg` daneben oder `--config FILE`; Änderungen auf der Seite Security werden in `policy.json` des Datenordners gespeichert und haben Vorrang vor der Datei | `server.cfg.example`, `docs/settings-contract.json` |
| EH3D-STUDIO | keine Datei: Sprache, Design und Aktualisierung liegen im Browser | seine Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | das README von EH3D-UPDATER |
| Knoten | ein Dokument im Flash, bearbeitet in der Web-Oberfläche des Knotens | das README des Knotens |
| Touchscreens | `hmi.cfg` in der Partition `config` des Moduls | `hmi.cfg.example` |
| Telefon-Apps | in der App: Serveradresse und Anmeldung | - |

EH3D-CAM-DEBUGGER hat außer der Datei für die Serververbindung keine eigene Einstellungsdatei; seine Grenzen sind Optionen der Kommandozeile.

## Schlüssel der Serververbindung

Programme, die mit dem Server sprechen, verwenden `server_address` (`host:port`; leer heißt aus), `server_token` und `server_machine` in ihrer eigenen Einstellungsdatei oder in der Maschinendatei. **Eine Datei, die ein Token enthält, ist ein Geheimnis**: Geben Sie sie nicht weiter und hängen Sie sie nicht an einen Bericht an.
