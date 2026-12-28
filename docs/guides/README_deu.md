# Benutzerhandbücher

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

Anleitungen für alle, die die Suite benutzen wollen. Die Referenzseiten eine Ebene höher ([SUITE_MAP.md](../SUITE_MAP.md), [CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md), [ARCHITECTURE.md](../ARCHITECTURE.md)) beschreiben, was es gibt; diese hier sagen, wie man damit arbeitet. Jede Anleitung gibt es auch auf Englisch, Spanisch, Französisch, Italienisch, Japanisch, Chinesisch und europäischem Portugiesisch (Links oben auf jeder Seite); die Übersetzungen wurden nicht von Muttersprachlern geprüft.

| Anleitung | Lesen, um |
|---|---|
| [OVERVIEW.md](OVERVIEW_deu.md) | zu wissen, welches Programm was tut und wie sie zusammenhängen |
| [GETTING_STARTED.md](GETTING_STARTED_deu.md) | die Suite am Rechner ohne Maschine auszuprobieren |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_deu.md) | ein Release herunterzuladen und zu prüfen, von wem es stammt |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_deu.md) | von einer Platine zu Gerber-, Bohr-, Isolations-, Konturfräs-, Schablonen- und Bestückungsdateien zu kommen |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_deu.md) | mit 3D-Drucker, Laser oder CNC zu arbeiten |
| [FABRICATION_deu.md](FABRICATION_deu.md) | einen Entwurf an eine Fabrik geben, wissen, wer ihn lesen darf, und Ergebnisse zurückerhalten |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_deu.md) | den Server zu betreiben und sich über Web, Programme und Telefone anzumelden |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_deu.md) | zu wissen, was die Platinen tun und wovor keine Software der Suite schützt |
| [SETTINGS_FILES.md](SETTINGS_FILES_deu.md) | die Datei zu finden, die eine Einstellung enthält |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_deu.md) | einen Exit-Code oder eine Ablehnung zu verstehen |

Schritt-für-Schritt-Arbeiten mit allen Befehlen stehen in den [Tutorials](../tutorials/README_deu.md), darunter [der Server auf einem Raspberry Pi CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_deu.md).

Die Begriffe der Suite stehen im [Glossar](../GLOSSARY.md) (auf Englisch).

## Vor jeder Bewegung lesen

**Die Suite wurde auf Rechnern getestet, nicht auf Maschinen.** Die einzige Ausnahme ist das serielle Protokoll von EH3D-DRILLPRO, das die Achsen einer Bungard CCD MTC bewegt hat (die Referenzfahrt und die Bewegungen jeder Achse). Kein vollständiger Auftrag ist auf einer Maschine gelaufen. Keine Firmware eines Knotens oder Touchscreens ist auf einer Platine gelaufen. Mit keiner Datei der Suite hat ein Laser gebrannt, ein Drucker gedruckt oder wurde eine Platine gefräst. Eine Person hat die Fenster von EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (nicht seine neueste Sicherheitsänderung), EH3D-SUITE-LAUNCHER, EH3D-STUDIO und der PHOENIX-Programme (PCB, PNP, CAD, CNC, LASER und 3DP) am Bildschirm gesehen, und sie funktionierten gut; die der anderen Programme wurden nicht am Bildschirm angesehen. Ein Fenster zu sehen sagt nichts über Hardware: Keine Maschine, Kamera oder Drucker wurde benutzt. Wenn eine Anleitung sagt, dass etwas funktioniert, bedeutet das, dass die Tests seines Repositorys bestehen.

Ein Programm der Suite ist niemals ein Sicherheitssystem. Behalten Sie Not-Aus, Endschalter und Schutzeinrichtungen der Maschine und ihrer Steuerung bei und bleiben Sie an der Maschine.
