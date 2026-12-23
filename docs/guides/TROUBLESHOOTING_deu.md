# Exit-Codes und Fehlersuche

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

## Exit-Codes der Kommandozeilenwerkzeuge

| Code | Bedeutung |
|---|---|
| `0` | erledigt |
| `1` | nicht erledigt: eine Prüfung hat etwas gefunden oder konnte nicht entscheiden, oder eine Datei ließ sich nicht lesen oder schreiben |
| `2` | falsche Benutzung: unbekannte Option oder unbekannter Befehl, oder etwas fehlt |
| `3` | mit Warnungen erledigt (zum Beispiel `eh3d-camdebug` oder ein Import von `phoenix`, der etwas ausgelassen hat) |
| `10` | es gibt etwas zu tun (der Updater: ein Update ist verfügbar) |

Noch folgt nicht jedes Programm der Tabelle; [CONVENTIONS.md](../CONVENTIONS.md) listet die Unterschiede auf. **Lesen Sie die letzten Zeilen der Ausgabe**, die sagen, was fehlgeschlagen ist. In einem Skript behandeln Sie jeden Code außer 0 (und 3, wenn Warnungen für Sie annehmbar sind) als Stopp.

## Programme

| Was Sie sehen | Ursache und was zu tun ist |
|---|---|
| Ein Build schlägt fehl, weil ein Ordner `EH3D-...` fehlt | Klonen Sie dieses Repository neben dieses ([GETTING_STARTED.md](GETTING_STARTED_deu.md)) |
| Eine Bohrdatei wird abgelehnt: kein Zahlenformat | Die Datei sagt nicht, wie ihre Zahlen geschrieben sind. Prüfen Sie es beim erzeugenden Programm und geben Sie `--drill-format` an (`mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz`); eine falsche Wahl verschiebt die Bohrungen |
| Ein Fehler nennt eine Zeile einer Einstellungsdatei | Ein unbekannter, doppelter oder außerhalb des Bereichs liegender Schlüssel: korrigieren Sie diese Zeile |
| `check` oder `simulate` endet mit 1, listet aber kein Problem | Das Ergebnis ist nicht eindeutig: Ein Teil der Datei konnte nicht untersucht werden |
| Die Ausgabedatei existiert bereits | Mehrere Programme überschreiben nie eine Datei: Wählen Sie einen anderen Namen oder geben Sie `--force` oder `--overwrite` an, falls das Programm die Option hat |
| Der Auftrag läuft, aber keine Maschine bewegt sich | Es gibt keine Maschinendatei, oder `connection = demo`: Das ist der Simulator |
| Leere Kästchen statt chinesischem oder japanischem Text | Installieren Sie eine CJK-Schrift |
| Kein Fenster unter Linux | Ein Fenster braucht X11 oder Wayland; über SSH verwenden Sie die `console`-Version von DRILLPRO oder ROUTEPRO |
| Ein Projekt meldet, es sei veraltet | Der Auftrag wurde geändert, nachdem das Ergebnis erzeugt war: Erzeugen Sie das Ergebnis neu |

## Server

Fehler der API haben die Form `{"error": "code", "detail": "..."}`.

| Was Sie sehen | Ursache und was zu tun ist |
|---|---|
| Andere Rechner können sich nicht verbinden | Standardmäßig lauscht er nur auf diesem Rechner: siehe `listen` und `network_open` |
| Er beendet sich beim Start mit 1 | Der Port ist belegt oder der Datenordner lässt sich nicht öffnen |
| Er beendet sich mit 2 | Eine Einstellung oder Datei hat die Prüfung nicht bestanden: führen Sie `eh3d-server --check` aus |
| `403 https_required` | Der Client ist nicht in einem privaten Netz: verwenden Sie den HTTPS-Proxy |
| `429 throttled` | Zu viele falsche Passwörter: warten |
| `403 forbidden` / `forbidden_scope` | Die Rolle ist zu niedrig / dem Token fehlt der Geltungsbereich |
| Ein Telefon oder neuer Browser kann keinen Auftrag starten | Es ist keine registrierte Station ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_deu.md)) |
| `409 machine_busy` | Auf einer Maschine läuft nur ein Auftrag zugleich |
| `422 wrong_machine` | Diese Auftragsart passt nicht zu dieser Verbindungsart |
| `409 question_changed` | Der Auftrag fragt jetzt etwas anderes: erneut lesen und das beantworten |
| `422 paths_changed` | Die Einstellungen der Maschine haben sich seit dem Anlegen des Auftrags geändert: neue Bahnen ansehen und erneut starten |
| `422 no_work` | Alle Werkzeuge oder Bohrungen wurden ausgelassen |
| Ein G-Code-Auftrag auf einer `grbl`-Maschine scheitert sofort | Der Server wurde ohne `--features serial` gebaut |
| `status` von `/api/v1/health` ist `degraded` | Die Festplatte nimmt keine Datei an oder ein Thread ist ausgefallen: Protokoll lesen und neu starten |

Jeder Code des Servers steht in `docs/error-codes.json` von EH3D-SERVER, die Code-Familien der Suite in [ERROR_CODES.md](../ERROR_CODES.md).

## Knoten

| Was Sie sehen | Ursache und was zu tun ist |
|---|---|
| Der Knoten verweigert die Steuerung | Kein Token gesetzt oder ein falsches |
| Die Oberfläche antwortet `409 machine_armed` | Ein Programm hält die Maschine: Er speichert keine Einstellungen, bis es loslässt |
| Sie haben das Passwort verloren | Halten Sie BOOT innerhalb der ersten dreißig Sekunden nach dem Einschalten acht Sekunden lang: Einstellungen und Benutzer werden gelöscht (EH3D-NODE-BUNGARD) |
| Der Knoten öffnet wieder `EH3D-SETUP-...` | Er hat eine Weile keine Adresse bekommen: Netz erneut einstellen |

Dies stammt aus der Dokumentation der Firmware, die nicht auf einer Platine gelaufen ist.

## Ein Download, der die Prüfung nicht besteht

Führen Sie ihn nicht aus. Laden Sie ihn erneut von der Release-Seite des Repositorys und prüfen Sie den verwendeten Schlüssel ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_deu.md)).

## Ein Problem melden

Eröffnen Sie ein Issue im Repository des Programms mit Version, Befehl, Ausgabe und einer kleinen erfundenen Datei, die es zeigt. Fügen Sie keine echten Platinen, Tokens oder Passwörter ein. Melden Sie eine Sicherheitslücke vertraulich (`SECURITY.md` des Repositorys).
