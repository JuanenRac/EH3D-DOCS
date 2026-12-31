# Von einer Platine zu den Maschinendateien

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

Die folgenden Schritte verketten die Programme der Suite. Jeder Befehl stammt aus der Dokumentation des jeweiligen Programms, aber **die ganze Kette wurde nie von Anfang bis Ende ausgeführt, nichts so Erzeugtes wurde gefräst, gebohrt, geschnitten oder bestückt, und kein anderes Werkzeug hat die Gerber- und Bohrdateien von PHOENIX-PCB geöffnet.** Prüfen Sie jede Datei vor dem nächsten Schritt. Ersetzen Sie großgeschriebene Namen durch Ihre eigenen.

Ein durchgerechnetes Beispiel mit einer kleinen Platine steht im [Tutorial von einer PCB zu den Bungard-Programmen](../tutorials/TUTORIAL_PCB_TO_BUNGARD_deu.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. Die Platine

EH3D-PHOENIX-PCB (`phoenix`) hat einen eigenen Editor, liest EAGLE- und KiCad-Entwürfe (Prototyp-Leser) und prüft eine Platine. Seine Tutorials in den acht Sprachen stehen in `docs/tutorials/` jenes Repositorys; beginnen Sie mit [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). Platinen aus einem anderen Entwurfswerkzeug können mit dessen Gerber- und Excellon-Dateien direkt zu Schritt 3 gehen.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` schreibt für jede Lage eine Gerber-X2-Datei (`NN_<layer>.gbr`), `drill_pth.drl` und `drill_npth.drl`, `placement.csv`, `bom.csv` und `manifest.json` mit der SHA-256 jeder Datei. Es liest die Dateien vor dem Schreiben zurück und ersetzt nie eine vorhandene Datei. Einzelheiten: `docs/EXPORT.md` jenes Repositorys.

## 2. Erst ansehen, dann schneiden

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Sehen Sie sich das Bild an: Maße in Millimetern, Bohrungen innerhalb des Kupfers, Lagen übereinander, gespiegelte Seiten.

## 3. Isolation des Kupfers (EH3D-ISOCAM)

**Ein Ursprung für alle Dateien.** ISOCAM verschiebt einen Plot (`.plt`), sodass keine Koordinate negativ ist, und lässt die Bohrdatei, wo sie ist, und eine Platine aus KiCad hat meist negative Y-Werte: Die Kontur würde gegenüber den Bohrungen versetzt gefräst. Geben Sie `isolate`, `drills` (Schritt 4) und `route` (Schritt 5) dieselben Werte für `--offset-x-mm` und `--offset-y-mm`, groß genug, dass alle Koordinaten positiv sind, und ergänzen Sie bei jedem Plot `--hpgl-shift-negative no`. Das [Tutorial](../tutorials/TUTORIAL_PCB_TO_BUNGARD_deu.md) rechnet die Zahlen für seine Platine aus.

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

Die Ausgabe ist G-Code für `.nc`, HP-GL für `.plt` und DXF für `.dxf`. Werkzeugdurchmesser, Tiefe, Vorschub und das Spiegeln der Unterseite sind Einstellungen: `eh3d-isocam config` zeigt jede mit ihrem Vorgabewert, und `--config FILE` oder eine gleichnamige Option ändert sie. ISOCAM räumt das Kupfer zwischen den Bahnen nicht aus, außer Sie verlangen es (`rubout-area`).

## 4. Bohren (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan` (wie `routepro-plan` unten) ist nicht in den Release-Paketen: Führen Sie es aus einer Kopie des Quellcodes mit `cargo run --release --bin drillpro-plan -- holes.ncd` aus. Es rechnet den Auftrag auf dem Papier mit denselben Bohrungen, Werkzeugen und derselben Maschinendatei durch wie ein Start (`--data DIR` ist der Ordner mit Werkzeugtabelle und Konfiguration) und meldet, wie weit jede Achse fährt. Eine Bohrdatei, die nicht sagt, wie ihre Zahlen geschrieben sind, wird abgelehnt, bis Sie wählen (`--drill-format`). Vergleichen Sie die Zahl der Bohrungen und die Größe des umschließenden Rechtecks mit der Platine. Öffnen Sie dann die Datei in `drillpro`; ohne Maschinendatei läuft sie auf dem Simulator.

## 5. Kontur fräsen (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO liest HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR`; andere Befehle werden gezählt und ignoriert). Tiefe, Durchgänge und Vorschübe jedes Stifts stehen in seiner Werkzeugtabelle. `eh3d-isocam route` hat die Kontur bereits um den Fräserradius nach außen versetzt (`route_tool_mm`, standardmäßig 1 mm), lassen Sie also bei seinem Plot `cutter_mm` in der Maschinendatei weg: ROUTEPRO würde die Bahn ein zweites Mal versetzen und die Platine würde größer. `cutter_mm` ist nur für eine Kontur, die in ihrem wirklichen Maß gezeichnet ist. EH3D-BUNGARD-GUI öffnet Bohr- und HP-GL-Dateien sowie Gerber- und DXF-Konturen und führt beide Auftragsarten aus.

## 6. Ein unebener Tisch

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` korrigiert Z mit einer Höhenkarte und lehnt Kreisbögen ab, sofern nicht `--arcs cut` angegeben wird. Die bisherigen Karten stammen von einem simulierten Taster (`eh3d-autolevel demo-map`); kein echter Tisch wurde vermessen.

## 7. Lotpastenschablone (EH3D-STENCILCAM)

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` meldet Öffnungen, die die Paste nicht freigeben würden. Die Ausgabe ist G-Code für einen Laser oder HP-GL für einen Plotter. Die Schnittfugenbreite (Kerf) Ihres Lasers muss gemessen und angegeben werden (`--kerf`). Es wurde keine Schablone geschnitten.

## 8. Bauteile bestücken (EH3D-PHOENIX-PNP)

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

Es liest Positionsdateien von KiCad und CSV-Tabellen; führen Sie zuerst `parts` aus und prüfen Sie, ob es Ihre verstanden hat, einschließlich der Drehung der Bauteile auf der Unterseite. Die Tabelle der Feeder schreiben Sie selbst (das Repository hat Beispiele). Alles läuft auf einer simulierten Maschine: Das Programm steuert keine Maschine und hat keine Kamera.

## Dieselbe Arbeit in einem Projekt

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` und `eh3d-stencilcam project convert FILE.eh3d` arbeiten an dem Auftrag in einem `.eh3d`-Projekt, speichern ihre Ergebnisse im eigenen Zweig und melden, wenn sich der Auftrag seitdem geändert hat ([PROJECT_FILE.md](../PROJECT_FILE.md)).
