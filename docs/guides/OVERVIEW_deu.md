# Überblick: welches Programm was tut und wie sie zusammenhängen

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

EH3D ist eine Sammlung einzelner Programme für eine kleine Werkstatt. Jedes ist für sich nützlich; sie tauschen **Dateien** aus, und die Programme, die Maschinen ansteuern, können ihre Arbeit außerdem an einen einzigen **Server** schicken. Jedes Repository liegt unter `https://github.com/JuanenRac/<name>`; die vollständige Liste mit Releases steht in der [Übersicht der Suite](../SUITE_MAP.md). Nichts davon hat einen Auftrag auf einer Maschine ausgeführt: siehe [die erste Seite der Anleitungen](README_deu.md).

## Nach dem, was Sie tun wollen

| Sie wollen | Programm | Befehl oder Fenster |
|---|---|---|
| Schaltplan und Platine zeichnen | EH3D-PHOENIX-PCB | `phoenix` |
| ein Gehäuse oder ein mechanisches Teil zeichnen | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| Gerber- und Bohrdateien ansehen | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| das Kupfer einer Platine fräsen (Isolation) | EH3D-ISOCAM | `eh3d-isocam` |
| eine Platine auf einer Bungard CCD bohren | EH3D-DRILLPRO oder EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| die Kontur einer Platine auf einer Bungard CCD fräsen | EH3D-ROUTEPRO oder EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| eine Lotpastenschablone schneiden | EH3D-STENCILCAM | `eh3d-stencilcam` |
| die Bestückung planen | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| 3D-drucken | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| mit dem Laser gravieren oder schneiden | EH3D-PHOENIX-LASER | `phoenix-laser` |
| ein G-Code-Programm auf einer CNC ausführen | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| Z für einen unebenen Tisch korrigieren | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| ein G-Code-Programm vor dem Ausführen prüfen | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| Passermarken in einem Bild finden | EH3D-VISION-STUDIO | `eh3d-vision` |
| eine Liste der Werkzeuge und ihres Verschleißes führen | EH3D-TOOL-MANAGER | `eh3d-tools` |
| die Programme von einer Stelle aus starten | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

Die Repositorys rund um das Entwurfswerkzeug (Prüfer, thermische Simulation, Fertigungsprofile, Entwurfsverlauf, Projektpass, Bauteildatenbank, Laborbrücke, Entwurfsexplorer und Validierungslabor) sind frühe Bibliotheken mit Kommandozeile, die nur mit Daten aus ihren eigenen Tests ausprobiert wurden. EH3D-HYDRA-BRIDGE ist geplant: Es gibt einen Vertragsvorschlag mit seinen Identitäten und noch keinen Adapter.

Die Planungswerkzeuge `drillpro-plan` und `routepro-plan` werden aus dem Quellcode gebaut; die Release-Pakete enthalten die Programme mit ihren Bildschirmen.

## Wie die Teile zusammenhängen

```text
 design                  CAM and checks                       machine
 ------                  --------------                       -------
 PHOENIX-PCB --Gerber--> ISOCAM, STENCILCAM, GERBERVIEWER
             --drill---> ISOCAM drills -> DRILLPRO ---------.
             --outline-> ISOCAM route  -> ROUTEPRO ---------+--> Bungard CCD (RS-232, USB, or NODE-BUNGARD)
             --positions-> PHOENIX-PNP                       |
 PHOENIX-CAD --STL-----> PHOENIX-3DP --G-code--> printer     |
             --DXF, SVG-> PHOENIX-LASER, PHOENIX-CNC         |
                                                             |
 DRILLPRO, ROUTEPRO, PHOENIX-CNC, PHOENIX-LASER, ... ---> EH3D-SERVER ---> nodes, GRBL controller, simulator
                                                             ^
                  STUDIO (web), ANDROID and IOS apps, touch screens
```

Die Pfeile zeigen, welche Datei oder Nachricht ein Programm für ein anderes erzeugt. Sie sind keine getestete Kette: Kein Entwurf hat sie ganz durchlaufen, und das Lesen einer Datei eines anderen Programms der Suite sollte jedes Mal geprüft werden (öffnen, Bohrungen zählen, Kontur ansehen).

## Die drei Wege, auf denen Programme Arbeit teilen

1. **Einfache Dateien**: Gerber, Excellon, HP-GL, DXF, SVG, STL, G-Code, CSV.
2. **Das `.eh3d`-Projekt**: eine Datei mit einem Zweig je Programm; ein Programm schreibt nur seinen eigenen Zweig und meldet, wenn sein Ergebnis veraltet ist ([PROJECT_FILE.md](../PROJECT_FILE.md)).
3. **Der Server**: Programme schicken Aufträge oder speichern Ergebnisse auf EH3D-SERVER, die dann andere Clients lesen ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_deu.md)). Jedes Programm funktioniert auch ohne ihn.

## Wer eine Maschine erreichen darf

Eine Maschine wird direkt von einem Programm (serielle Schnittstelle oder Knoten, in seiner Maschinendatei eingestellt) oder vom Server erreicht. Web-Oberfläche, Telefon-Apps und Touchscreens sprechen nur mit dem Server. Ohne jede Konfiguration laufen DRILLPRO, ROUTEPRO und BUNGARD-GUI auf einem **Simulator** und bewegen nichts.
