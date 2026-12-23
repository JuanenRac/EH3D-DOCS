# Anleitung: vom CAD-Teil zur 3D-Druckdatei

Sie erstellen mit EH3D-PHOENIX-CAD ein Elektronikgehäuse, teilen es in eine Wanne und einen flachen Deckel und machen mit EH3D-PHOENIX-3DP aus beiden G-Code.

*Übersetzung ohne Prüfung durch Muttersprachler.*

**Was geprüft wurde:** jeder Befehl unten wurde mit den veröffentlichten Windows-Paketen ausgeführt (PHOENIX-CAD 0.2.2, PHOENIX-3DP 0.1.9). **Es wurde nichts gedruckt**, kein Druckerprofil wurde an einem Drucker erprobt, und kein anderes CAD- oder Slicer-Programm hat die Dateien geöffnet.

## Vorbereitung

Laden Sie beide Pakete herunter und prüfen Sie sie: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_deu.md) (englisch). Starten Sie jedes Programm aus seinem Ordner oder mit vollem Pfad (in Windows PowerShell `.\name`). Alle Befehle nehmen `--lang en|es|de|fr|it|ja|zh|pt`; hier wird `en` benutzt, damit die zitierten Meldungen genau stimmen.

## 1. Projekt anlegen

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

Die Vorlagen sind `box`, `plate`, `frame` und `assembly`. Das Gehäuse misst außen 104 x 64 x 35 mm und innen 100 x 60 x 30 mm, mit USB-Öffnung, Lüftung, runden Ecken, vier Stehbolzen und Deckel. `check` führt jeden Schritt als `valid` auf und meldet `It fits` mit dem Freiraum um die Platine.

## 2. Ein Maß ändern

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` und `width` sind die Innenmaße in Millimetern. Tragen Sie Ihre ein und führen Sie `check` erneut aus. Die Anleitung bleibt bei 100 und 60.

## 3. Den Deckelschritt ausschalten

Mit Deckel ist die exportierte STL **ein einziger geschlossener Körper**: der Deckel ist mit dem Gehäuse verbunden. Um die Wanne offen zu drucken, speichern Sie eine Variante ohne Deckel und wenden sie an:

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` speichert das Projekt mit unterdrücktem Schritt `lid`.

## 4. Exportieren und teilen

Die obere Wand beginnt bei Z = 32 mm (2 mm Boden und 30 mm Innenraum). Exportieren Sie die STL und schneiden Sie dort:

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` ist 104 x 64 x 32 mm und `lid-flat.stl` 104 x 64 x 3 mm; beide enden mit `Printable: closed, wound the same way everywhere and holds volume`. **Der so erzeugte Deckel ist eine glatte Platte: ohne Schraubenlöcher und ohne Zentrierlippe.** Eine vorhandene Datei wird nur mit `--overwrite` überschrieben.

Im Fenster (`eh3d-phoenix-cad box.phoenixproj`) findet sich derselbe Export im Menü **Exportieren**.

## 5. Drucker wählen und Platz prüfen

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

Der Drucker ist ein Name aus der Liste; nehmen Sie Ihren. `printers` kennzeichnet nicht verifizierte Profile.

## 6. Slicen

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

Die Prozesse sind `draft`, `standard`, `fine` und `strong`; `--set "key=value;key=value"` ändert einzelne Einstellungen und `--filament ID` wählt ein Filament der Liste. In diesem Beispiel hat die Wanne 160 Schichten und etwa 3 h geschätzte Zeit, der Deckel 15 Schichten und etwa 1 h. Die Zeit ist eine Schätzung. Eine Temperatur oder Geschwindigkeit über der Grenze des Profils wird abgelehnt, nie heruntergesetzt; `check-profile` nennt die Grenzen, die nicht geprüft werden konnten, weil der Hersteller keine angibt.

## Vor dem Drucken

Sehen Sie sich den G-Code in einem Betrachter an, besonders die ersten Schichten, prüfen Sie die Startzeilen für Ihren Drucker (`G28`, Temperaturen) und bleiben Sie beim ersten Versuch dabei. Die Teile wurden nicht gedruckt: messen Sie die Passung von Platine und Deckel an einem ersten Druck.
