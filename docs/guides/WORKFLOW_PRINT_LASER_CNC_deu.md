# 3D-Druck, Laser und CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

**Nichts auf dieser Seite ist auf einem echten Drucker, Laser oder einer CNC gelaufen, und eine Person hat die Fenster der PHOENIX-Programme am Bildschirm gesehen, wo sie gut funktionierten, ohne sie Punkt für Punkt zu prüfen.** Eine Datei, die eine Prüfung des Programms besteht, ist noch keine für Ihre Maschine sichere Datei.

Durchgerechnete Beispiele: [vom CAD-Teil zur 3D-Druckdatei](../tutorials/TUTORIAL_CAD_TO_3DP_deu.md) und [eine Platte auf Laser und CNC](../tutorials/TUTORIAL_LASER_AND_CNC_deu.md).

## 3D-Druck (EH3D-PHOENIX-3DP, `phoenix-3dp`)

Es liest STL, OBJ und 3MF, slict mit einem eigenen kleinen Slicer und schreibt G-Code für die Dialekte Marlin, Klipper, RepRapFirmware und Bambu. Die Druckerprofile stammen aus öffentlichen Daten, und keines wurde auf einem Drucker ausprobiert.

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

Eine Temperatur oder Geschwindigkeit über dem, was das Profil erlaubt, wird abgelehnt, nicht gekappt. `--process draft|standard|fine|strong` wählt einen Ausgangsprozess, und `--set "key=value;key=value"` ändert Einstellungen. Die Verbindungen zu Druckern (Moonraker, OctoPrint, Bambu) wurden nur gegen Simulatoren ausprobiert, und bei der direkten Verbindung zu einem Bambu-Drucker ist standardmäßig jeder Befehl abgeschaltet. Der Server kann Drucker auch **nur lesend** beobachten ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_deu.md)).

## Laser (EH3D-PHOENIX-LASER, `phoenix-laser`)

Es graviert Bilder und schneidet oder füllt SVG-, DXF- und LBRN2-Zeichnungen.

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

Stellen Sie Leistung, Geschwindigkeit, Durchgänge und Strahlbreite jeder Ebene in der Einstellungsdatei ein (`docs/vector-settings.md` jenes Repositorys); `verify` prüft das Programm gegen die Grenzen, die Sie angeben. Erstellen Sie zuerst das Kalibrierraster auf einem Reststück. Ein Laser braucht eine Einhausung, die richtige Schutzbrille, eine zum Material passende Absaugung und eine Person, die zusieht; manche Materialien geben giftige Dämpfe ab und dürfen nicht geschnitten werden. Keine Software der Suite weiß, was unter dem Strahl liegt.

## CNC (EH3D-PHOENIX-CNC, `phoenix-cnc`)

Das Fenster steuert standardmäßig eine **simulierte** Maschine: Position, Handfahren, Nullpunkt, Referenzfahrt, ein G-Code-Programm mit Pause und Stopp und seinen Weg auf dem Tisch gezeichnet.

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

Die simulierte Maschine nimmt nur gerade Bewegungen an: Bögen, Bearbeitungszyklen und Antasten werden auf dem Papier geprüft und zeitlich berechnet, und ein Programm damit hält auf dem Simulator an dieser Zeile an. Eine serielle Schnittstelle wird nur für GRBL, grblHAL oder Marlin geöffnet; alle wurden nur gegen Simulatoren ausprobiert. Der Not-Aus des Fensters ist kein Sicherheitskreis.

### Ein Programm zuerst prüfen (EH3D-CAM-DEBUGGER)

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

Es meldet die Zeit (eine obere Schranke), Eilgänge ins Material, Bewegungen neben den Tisch, Schnitte bei stehender Spindel und den Kopf über Spannmitteln. Es endet mit 1 bei einem Alarm und mit 3, wenn es nur Warnungen gibt.

## Woher die Zeichnungen kommen

EH3D-PHOENIX-CAD (`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`) erstellt Gehäuse und Teile; kein anderes CAD-Programm hat seine Dateien geöffnet, und nichts wurde daraus gedruckt oder gefertigt. Siehe `docs/EXPORT.md` jenes Repositorys.
