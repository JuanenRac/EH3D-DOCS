# Anleitung: eine Platte auf dem Laser und auf der CNC

Sie bereiten dieselbe kleine Platte (mit Loch und Feld) mit EH3D-PHOENIX-LASER für einen Laser und mit EH3D-PHOENIX-CNC für eine CNC vor und prüfen jedes Programm, bevor sich etwas bewegt.

*Übersetzung ohne Prüfung durch Muttersprachler.*

**Was geprüft wurde:** jeder Befehl unten wurde mit den veröffentlichten Windows-Paketen ausgeführt (PHOENIX-LASER 0.2.4, PHOENIX-CNC 0.3.3, CAM-DEBUGGER 0.1.5), mit Dateien und Simulatoren. **Es wurde nichts gelasert oder gefräst, und keine echte Steuerung war angeschlossen**, auch nicht für den Lasermodus `$32=1`.

## Vorbereitung

Laden Sie die Pakete herunter und prüfen Sie sie: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_deu.md) (englisch). Das Laserpaket enthält den hier benutzten Ordner `examples` (`plate.svg`, `plate.dxf`, `plate.cfg`, `safety.cfg`); der CNC-Teil benutzt daraus ebenfalls `plate.dxf`. Führen Sie die Befehle in dem Ordner aus, der `examples` enthält, mit den Programmen im `PATH` oder mit vollem Pfad.

Ein Laser braucht Einhausung, eine Schutzbrille für seine Wellenlänge, Absaugung und eine Person, die aufpasst. Eine CNC braucht ihre Schutzeinrichtungen, ihren Not-Aus und ein gespanntes Werkstück. Keine Software der Suite ist ein Sicherheitssystem.

## Teil 1: Laser

### 1. Lasermodus der Steuerung

Eine GRBL-Steuerung muss im Lasermodus sein, `$32=1`, und `$30` muss die volle Leistung des Programms sein (1000 in `plate.cfg`). Mit `$32=0` kann der Strahl bei stehendem Kopf an bleiben. Speichern Sie die Antwort der Steuerung auf `$$` in einer Textdatei und prüfen Sie sie (es wird nichts an die Maschine gesendet):

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

Mit `$32=0` endet der Befehl mit `1` und meldet, dass der Lasermodus aus ist. Setzen Sie `$32=1` mit Ihrem eigenen Sendeprogramm; `phoenix-laser grbl laser-mode on` kann das nur bei einer Steuerung mit Netzwerkanschluss (`--address HOST:PORT --confirm-write --confirm-dangerous`) und wurde nur gegen einen Simulator erprobt (`--simulator`).

### 2. Testquadrate auf Restmaterial

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

Es entstehen 12 Quadrate, Leistung 20 bis 80 % gegen 1000 bis 3000 mm/min. Brennen Sie sie auf einen Rest Ihres Materials und tragen Sie Leistung und Geschwindigkeit in die Lagen der `.cfg`-Datei ein.

### 3. Das Programm erzeugen

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` sagt, was jede Farbe tut: Rot wird hier mit 90 % und 300 mm/min in zwei Durchgängen geschnitten, Blau mit 25 % graviert. `verify` endet mit `verdict: pass`.

Warum `--origin 40,40`: ohne ihn rückt die Schnittbreitenkorrektur den Schnitt auf -0.1 mm, außerhalb des Bettes, und `safety.cfg` verbietet außerdem das Brennen in einer Spannerzone von 0 bis 25 mm; `verify` meldet dann `verdict: FAIL` mit den Gründen. Tragen Sie Ihr Bett (`bed_x_mm`, `bed_y_mm`) und Ihre Zonen in die Einstellungsdatei ein.

`plate.cfg` senkt Z bei jedem Schneiddurchgang um 0,1 mm (`focus_step = -0.1`). Entfernen Sie die Zeile, wenn Ihre Maschine keine per Software gesteuerte Z-Achse hat.

### 4. Rahmen fahren, dann brennen

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang de
```

`frame.nc` fährt das Rechteck des Auftrags mit ausgeschaltetem Laser ab (38,2 x 23,2 mm bei 39,9, 39,9). Lassen Sie es zuerst laufen und sehen Sie, wohin der Kopf fährt. `checklist` gibt die Schritte eines ersten Laufs zum Abhaken aus. Senden Sie dann `plate.nc` mit dem Programm, das Sie für Ihre Steuerung benutzen.

## Teil 2: CNC

### 5. Ein Programm aus der Zeichnung

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` liest 3 Bahnen und schreibt Schnitte entlang dieser, 1 mm tief in zwei Zustellungen von 0,5 mm (`import_depth`, `import_pass`, `import_feed` in den Bewegungseinstellungen). Die Fräsermitte folgt der Bahn: der Fräserradius wird nicht korrigiert. `--report` endet mit `1` und warnt, dass **mit stehender Spindel** geschnitten wird und das Programm kein Ende hat.

### 6. Spindel und Ende ergänzen

Öffnen Sie `part.nc` in einem Texteditor. Diese zwei Zeilen an den Anfang:

```text
M3 S10000
G4 P2
```

und diese zwei ans Ende:

```text
M5
M30
```

Speichern Sie als `part-run.nc`. Nehmen Sie die Drehzahl für Ihr Werkzeug und Material.

### 7. Prüfen

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

Der Bericht meldet `Nothing looks wrong` und `eh3d-camdebug` meldet `no findings`: 38 x 23 mm, Z von -1 bis 5 mm. Geben Sie für jede Spannpratze `--clamp X0,Y0,X1,Y1,HÖHE` an. Diese Prüfungen lesen die Datei; Rohteil und Werkzeug kennen sie nicht.

### 8. Auf der simulierten Maschine versuchen

```bash
phoenix-cnc part-run.nc
```

Das Fenster steuert eine **simulierte** Maschine, solange kein Anschluss angegeben ist. Drücken Sie **Starten**; **Pause**, **Fortsetzen** und **Programm stoppen** wirken auf den Lauf. Eine echte GRBL-Steuerung wird mit `--grbl PORT` gewählt (in einem Build mit serieller Unterstützung) und braucht zusätzlich `--start-real` zusammen mit `--start`. Alle Steuerungsdialekte wurden nur gegen Simulatoren erprobt. Vor dem ersten echten Schnitt: Nullpunkt setzen, ohne dass das Werkzeug das Werkstück berührt (**XYZ nullen**), einmal über dem Rohteil fahren und die Hand am Not-Aus halten.

## Das Laserprogramm im CAM-DEBUGGER

`eh3d-camdebug check plate.nc --laser --table 300,200` liest auch ein Laserprogramm. Wegen der Z-Schritte von `focus_step` meldet es Eilgänge unter der Oberfläche (Z = 0 gilt als Materialoberseite): das kommt von den Fokusschritten, beurteilen Sie es also mit Kenntnis Ihres Z-Nullpunkts.
