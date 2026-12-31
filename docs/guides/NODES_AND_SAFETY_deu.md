# Knoten, Touchscreens und Sicherheit

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

## Die Regel

**Kein Programm, Knoten oder Bildschirm der Suite ist eine Sicherheitseinrichtung.** Not-Aus, Endschalter, Schutzeinrichtungen, Einhausung und Verriegelungen gehören zur Maschine und sind so verdrahtet, dass sie auch bei ausgeschalteten Rechnern und Platinen wirken. Die Software versucht im Fehlerfall anzuhalten und abzulehnen, aber **nichts davon wurde auf echter Hardware nachgewiesen**: Keine Firmware der Suite wurde auf eine Platine geflasht oder dort ausgeführt.

## Die Platinen

| Platine | Wofür sie da ist | Stand |
|---|---|---|
| EH3D-NODE-BUNGARD (ESP32-S3) | bringt die RS-232-Schnittstelle der Steuereinheit einer Bungard CCD ins Netz, liest ihre Lampen, treibt eine Spindel | Firmware baut; nie auf einer Platine gelaufen; die Trägerplatine ist ein Entwurf auf dem Papier |
| EH3D-NODE-BUNGARD-AUX (ESP32-S3) | am Bohrkopf: Höhe des Tisches per Laser, Drehzahl und Temperatur der Spindel, Kamera, LED-Ring, ein Schutzausgang | Firmware baut; nie gelaufen; kein Sensor wurde ausgelesen |
| EH3D-NODE-BUNGARD-HMI, EH3D-NODE-HMI-GUI (ESP32-P4-Bildschirme) | Touch-Panel neben einer Maschine | Images gebaut; nie auf einem Modul gelaufen; noch keine direkte Verbindung zu einer Maschine |
| EH3D-NODE-PNP-HEAD, EH3D-NODE-PNP-FEEDER | Kopf und Band-Feeder eines Bestückungsautomaten | Regeln und ein Simulator; experimentelle Images veröffentlicht, **nie auf einer Platine gelaufen** |

## Was der Knoten der Maschine tut, wenn etwas schiefgeht (nur am Rechner getestet)

* Ohne das richtige Token nimmt er nichts an, was bewegt; ohne gesetztes Token verweigert er die Steuerung.
* Bytes werden nur angenommen, solange die Verbindung scharfgeschaltet ist.
* Eine Verbindung, die 3 Sekunden schweigt (`idle_ms`) oder abbricht: Die Warteschlange wird geleert, die Motortreiber werden abgeschaltet und die Spindeldrehzahl geht auf 0. Ein Schalter, standardmäßig aus, lässt ihn stattdessen den eingereihten Auftrag beenden.
* Seine Oberfläche hat eine Stopptaste für Administratoren.
* Er hat einen **physischen Not-Aus-Eingang, der ab Werk ausgeschaltet ist** (`machine.estop`): Solange er aus ist, liest der Knoten eine daran angeschlossene Taste nicht. Schalten Sie ihn mit `estop.enabled` ein (die Oberfläche fragt das Kennwort erneut ab), verdrahten Sie die Taste als Öffnerschleife gegen Masse über einen geschützten Eingang (`docs/WIRING.md`) und prüfen Sie ihn, durch Drücken und durch Abziehen einer Ader (`docs/HARDWARE_CHECKLIST.md`). Er stoppt Spindel und Bewegung über die Firmware und ersetzt daher nicht den Stoppkreis der Maschine. Die Endschalter sieht der Knoten nur über die Lampen.
* Die Verbindung ist nicht verschlüsselt. Halten Sie die Knoten in einem eigenen Netz.

Der Knoten des Bohrkopfs öffnet seinen Schutzausgang, wenn die Spindel zu schnell oder zu heiß ist, und wertet einen stummen Temperatursensor als heiß. Dieser Ausgang ist ein Signal für die Stoppleitung der Steuereinheit, kein Ersatz dafür: Verdrahten Sie ihn so, dass ein toter Knoten die Spindel anhält.

Ein Bestückungsknoten geht in einen sicheren Zustand, wenn er den Server nicht mehr hört, und wartet auf eine Person.

## Ersteinrichtung eines Knotens (noch nicht auf einer Platine ausprobiert)

1. Laden Sie die `-complete.bin` **Ihrer Platine** herunter und prüfen Sie sie ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_deu.md)).
2. Flashen Sie sie per Kabel: `python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`.
3. Verbinden Sie sich mit dem WLAN `EH3D-SETUP-xxxxxx`, das der Knoten öffnet. Sein Passwort ist der Einrichtungscode, der auf der USB-Konsole des Knotens angezeigt wird.
4. Öffnen Sie `http://192.168.4.1/`, legen Sie den Administrator an, stellen Sie dann das Netz ein und unter **Machine** ein Token mit 8 bis 64 Zeichen.

Das ist das Verfahren von EH3D-NODE-BUNGARD (`docs/NODE_FIRMWARE.md`). Die anderen Knoten haben ihre eigene `README.md` und `docs/`. Jedes Knoten-Repository hat außerdem `docs/USER_MANUAL.md` und `docs/WIRING_AND_FLASHING.md` in acht Sprachen; die Verdrahtung dieses Knotens steht auch in `docs/WIRING.md`.

## Vor dem ersten Auftrag auf einer echten Maschine

1. Lesen Sie `docs/HARDWARE_CHECKLIST.md` jeder benutzten Platine und von EH3D-DRILLPRO für die serielle Verbindung. Ein nicht bestandener Stopptest heißt: keinen Auftrag ausführen.
2. Testen Sie den Not-Aus der Maschine selbst mit allem angeschlossen und noch einmal bei ausgeschaltetem Rechner.
3. Stellen Sie die Grenzen für Verfahrweg, Geschwindigkeit und Spindel Ihrer Maschine ein, zunächst vorsichtig.
4. Bewegen Sie jede Achse in kleinen Schritten ohne Bohrer in der Spindel. Prüfen Sie Richtung und Weg mit einem Lineal.
5. Führen Sie vor dem Schneiden einen Auftrag in der Luft über dem Werkstück aus.
6. Bleiben Sie mit dem Stopp in Reichweite an der Maschine, bis er fertig ist.

## Absichtlich vorsichtige Schalter

Die Sicherheitsschalter des Servers und die Sperren der Bildschirme (Bestätigung am Bildschirm, ein gehaltener Hardware-Stopp, gesprochene Befehle aus) beginnen in der strengen Stellung. Ein falscher oder unbekannter Wert in einer Einstellungsdatei wird abgelehnt oder fällt auf die sichere Vorgabe zurück. Einen zu lockern ist Ihre Entscheidung: Lesen Sie zuerst, was er tut.
