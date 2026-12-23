# Erste Schritte, ohne Maschine

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

Diese Seite führt einen Rechner von null zu einem ersten Ergebnis. Nichts hier bewegt eine Maschine.

## 1. Wählen, wie Sie ein Programm bekommen

* **Ein Release-Paket** (kein Compiler nötig): herunterladen, prüfen und entpacken: [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_deu.md).
* **Aus dem Quellcode**: Sie brauchen Git und eine stabile Rust-Toolchain (das README jedes Repositorys nennt die älteste funktionierende Version). Klonen Sie die Repositorys **nebeneinander in einen Ordner**, denn mehrere holen Code per Pfad von ihren Nachbarn. EH3D-COMMON und EH3D-CORE-LIBS sind die üblichen Nachbarn; ISOCAM braucht GERBERVIEWER, ROUTEPRO braucht DRILLPRO, der Server braucht DRILLPRO und ROUTEPRO, und BUNGARD-GUI braucht COMMON, DRILLPRO und ROUTEPRO.

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO` (in diesem Repository ausgeführt) listet und klont, was ein Repository braucht; es wurde nur mit Test-Repositorys ausprobiert.

## 2. Eine Platinendatei ansehen

In EH3D-GERBERVIEWER:

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` öffnet sich in jedem Webbrowser. Mit einem Release-Paket ersetzen Sie `cargo run --release --` durch `eh3d-gerberview`.

## 3. Isolationsbahnen erzeugen

In EH3D-ISOCAM:

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` endet mit dem Code 1, wenn es eine Stelle findet, an der das Werkzeug nicht passt, und auch, wenn es einen Teil der Lage nicht untersuchen konnte.

## 4. Das Bohrprogramm auf seinem Simulator ausführen

Führen Sie in EH3D-DRILLPRO `run.bat` (Windows) oder `./run.sh` (Linux, macOS) aus. Ohne Maschinendatei läuft der Auftrag auf dem eingebauten Simulator. Die klassischen Bildschirme öffnen ein Menü mit `Alt` plus dem hervorgehobenen Buchstaben; `Esc` geht zurück.

## 5. Ein Fenster öffnen

Mit Fenster gebaute Programme öffnen es, wenn sie ohne Argumente gestartet werden (aus dem Quellcode: `cargo run --release --features gui` oder der Name des Fensterprogramms, den das README nennt). Eine Person hat die Fenster von EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (nicht seine neueste Sicherheitsänderung), EH3D-SUITE-LAUNCHER, EH3D-STUDIO und der PHOENIX-Programme (PCB, PNP, CAD, CNC, LASER und 3DP) am Bildschirm gesehen, und sie funktionierten gut; die der anderen Programme wurden nicht am Bildschirm angesehen. Ein Fenster zu sehen sagt nichts über Hardware: Keine Maschine, Kamera oder Drucker wurde benutzt. Rechnen Sie mit Ecken und Kanten. Die Sprachen sind Englisch, Spanisch, Deutsch, Französisch, Italienisch, Japanisch, Chinesisch und europäisches Portugiesisch. Chinesisch und Japanisch brauchen eine CJK-Schrift im System.

## 6. Den Server mit einer simulierten Maschine ausprobieren

Folgen Sie [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_deu.md): Eine Maschine mit der Verbindung `demo` ist ein Simulator.

## Bevor Sie jemals eine echte Maschine anschließen

Lesen Sie [NODES_AND_SAFETY.md](NODES_AND_SAFETY_deu.md). Beginnen Sie dann mit dem Not-Aus der Maschine in Reichweite, der Spindel ohne Bohrer und ohne Werkstück auf dem Tisch.
