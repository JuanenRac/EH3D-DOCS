# Anleitung: von der Leiterplatte zu den Bungard-Programmen

Sie bringen eine kleine Platine (30 mm mal 20 mm, zwei Widerstände, eine Durchkontaktierung) von der Entwurfsdatei zu den Dateien, die EH3D-DRILLPRO und EH3D-ROUTEPRO laden: Bohrungen, Isolationsbahnen und Umriss.

*Übersetzung ohne Prüfung durch Muttersprachler.*

**Was geprüft wurde:** jeder Befehl unten wurde mit den veröffentlichten Windows-Paketen ausgeführt (PHOENIX-PCB 0.3.0, GERBERVIEWER 0.1.6, ISOCAM 0.2.7, DRILLPRO 0.3.1, ROUTEPRO 0.2.8), und die drei Dateien wurden ohne Maschine in die beiden Bungard-Programme geladen. **Es wurde nichts gebohrt, gefräst oder geschnitten.** Kein vollständiger Auftrag der Suite ist auf einer Bungard-Maschine gelaufen.

## Vorbereitung

* Laden Sie die Pakete herunter und prüfen Sie sie: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_deu.md) (englisch). Starten Sie jedes Programm aus dem entpackten Ordner oder geben Sie den vollen Pfad an. In Windows PowerShell schreibt man ein Programm im aktuellen Ordner als `.\name`.
* Die Beispielplatine ist `examples/tutorials/kicad/demo.kicad_pcb` im Repository EH3D-PHOENIX-PCB, mit der Regeldatei `examples/tutorials/rules_relaxed.json`. Beide sind nicht im Release-Paket: holen Sie sie aus dem Repository. Die Befehle setzen voraus, dass sie im Arbeitsordner liegen.

## 1. Platine prüfen und Fertigungsdateien schreiben

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` gibt `Confirmed: 0` und `Inconclusive: 0` aus. `export` schreibt zehn Dateien in den neuen Ordner `fab`, darunter `02_f_cu.gbr` (Kupfer oben), `06_edge_cuts.gbr` (Umriss), `drill_pth.drl` (durchkontaktierte Bohrungen) und `manifest.json`.

## 2. Vor dem Schneiden ansehen

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` meldet, dass die Bohrungen im Kupfer liegen (mit nur einer Kupferlage gibt es nichts auszurichten). Lassen Sie den Umriss bei `check` weg: es vergleicht die Mittelpunkte der Lagen, und Kupfer, das nicht in der Platinenmitte liegt, lässt die Prüfung scheitern. Öffnen Sie `view.svg` im Browser und prüfen Sie Größe, Bohrungen und gespiegelte Seiten.

## 3. Ein Nullpunkt für alle Dateien

Die exportierte Platine hat negative Y-Koordinaten (von 0 bis -20). Verschieben Sie jede Ausgabe von ISOCAM um denselben Betrag, damit alle positiv sind und denselben Nullpunkt haben:

```text
--offset-x-mm 5 --offset-y-mm 25
```

Die Platine liegt dann von X 5 bis 35 mm und von Y 5 bis 25 mm. Bei einer Plotdatei (`.plt`) zusätzlich `--hpgl-shift-negative no` angeben. **Ohne diese Option verschiebt ISOCAM die Plotdatei selbst, und sie passt nicht mehr zur Bohrdatei.**

## 4. Isolationsbahnen

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` antwortet `the tool fits between every piece of copper`. Das Ergebnis ist eine HP-GL-Datei für ROUTEPRO: 8 Bahnen, Stift `SP1` für den ersten und `SP2` für den zweiten Durchgang. Das Werkzeug ist 0,2 mm (`fine_tool_mm`); `eh3d-isocam config` listet alle Einstellungen mit Vorgabewert. Eine Unterseite muss gespiegelt werden (Einstellung `mirror`); dieses Beispiel hat nur eine Oberseite. Für eine G-Code-Maschine schreiben Sie `iso.nc` und prüfen es mit `eh3d-isocam simulate iso.nc`.

## 5. Bohrungen und Umriss

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` enthält 3 Bohrungen: `T1` (0,3 mm, die Durchkontaktierung) und `T2` (0,8 mm, zwei Pads). `outline.plt` ist eine Bahn, bereits um den Radius eines 1-mm-Fräsers (`route_tool_mm`) nach außen versetzt. Setzen Sie deshalb kein `cutter_mm` in der Maschinendatei von ROUTEPRO: die Bahn würde zweimal versetzt.

## 6. Bohren: EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang de
```

Ohne Maschinendatei läuft der Auftrag im eingebauten Simulator. Der Hauptbildschirm zeigt `Total 00003` (Gesamt), den Dateinamen, X von 15.01 bis 24.99 und Y von 13.00 bis 15.01 mm. Der hervorgehobene Buchstabe jeder Beschriftung drückt die Taste. Vor einer echten Platine:

* **Versatz** (zwei Felder, und die Schaltfläche **Versatz**, um sie durch Bewegen des Kopfs zu setzen): wo der Nullpunkt Ihrer Dateien auf dem Tisch liegt. Das Paket beginnt mit 2,50 mm.
* **Platte** (unter Z): Platinendicke. Das Paket beginnt mit 1,00; für eine übliche Platine 1,60 eintragen. **Unterl.** ist die Opferplatte darunter.
* **Werkz.**: die Werkzeugtabelle. Zeile `01` ist `T1` der Datei und Zeile `02` ist `T2`; die Nummern sind keine Durchmesser. Im Paket haben beide Zeilen einen **Hub** (wie weit die Spitze über die Platine hinausgeht) von 0.0: stellen Sie ein, was Ihre Bohrer brauchen, und prüfen Sie **Vorsch.** und **Spindel**.
* **Konfig.**: die Begrenzung ist die wirkliche Größe Ihres Tisches.
* **Start**: das Programm fragt `Spindel starten?` (**Achtung!**) und zeigt dann für jedes Werkzeug **Werkzeugwechsel**. `Esc` öffnet **UNTERBROCHEN / Wie weiter?** mit **Weiter** und **Abbruch**.

Die Schaltfläche **Laden** öffnet eine andere Datei. `drillpro-console` zeichnet dieselben Bildschirme in einem Terminal.

## 7. Isolation und Umriss: EH3D-ROUTEPRO

ROUTEPRO nimmt die Tiefe jedes Stifts aus seiner Tabelle: Stift `SP1` fräst mit Zeile `01`. **In der Tabelle des Pakets fräsen die Zeilen 01 und 02 1,8 mm tief in zwei Durchgängen: mit dieser Tabelle würde die Isolation die Platine zersägen.** Legen Sie für die Isolation einen Ordner mit eigener Kopie von `ROUTEPRO.RTD` und `ROUTEPRO.RCF` an:

1. Kopieren Sie beide Dateien in einen neuen Ordner `iso-tools`.
2. Ändern Sie in `iso-tools/ROUTEPRO.RTD` die Zeilen `01` und `02` in `0.1 01 0500 0200 60000` (Tiefe, Durchgänge, Vorschub, Eintauchvorschub, Spindel) und behalten Sie die Nummer am Zeilenanfang. Das sind Startwerte für einen Versuch auf Restmaterial, kein erprobtes Rezept.

```bash
routepro iso.plt --data iso-tools --lang de
routepro outline.plt --lang de
```

Der erste Bildschirm zeigt `Total 00008`, der zweite `Total 00001` mit X von 4.50 bis 35.50 und Y von 4.50 bis 25.50 mm: die Platine, um den Fräserradius vergrößert. Stellen Sie **Versatz** und **Platte** wie in DRILLPRO ein, prüfen Sie **Werkz.** und drücken Sie **Start**. Der Umriss nutzt Zeile `01` der normalen Tabelle (1,8 mm, zwei Durchgänge).

Eine sinnvolle Reihenfolge an der Maschine ist Bohren, Isolation, Umriss, ohne die Platine dazwischen zu bewegen.

## Vor einer echten Maschine

Die Programme starten im Simulator. Eine echte Maschine wird in der Datei `machine.cfg` gewählt (Kopie von `machine.cfg.example`), und von da an **bewegt Start die Maschine**. Lesen Sie `GUIDE_deu.txt` aus dem Paket und [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_deu.md). Testen Sie zuerst ohne Werkzeug in der Spindel und mit der Hand am Netzschalter: die Programme sind kein Sicherheitssystem. Das serielle Protokoll hat die Achsen einer Bungard CCD MTC bewegt; kein Bohr- oder Fräsauftrag ist darauf gelaufen.
