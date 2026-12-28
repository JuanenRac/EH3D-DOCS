# Fertigung: vom Entwurf zur Fabrik und zurück

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

Ein `.eh3d`-Projekt kann enthalten, was jemand anderes zum Herstellen des Produkts braucht, und das Hergestellte zurückbringen. Diese Anleitung sagt, was hineingehört, wer es sehen darf und was das Haus verlässt. Die Arbeit mit allen Befehlen steht im [Tutorial](../tutorials/TUTORIAL_FABRICATION_deu.md), mit einem erfundenen Beispiel.

**Nur auf Computern erprobt.** Keine Fabrik, kein Bestücker, kein Chip-Programmiergerät und kein Messgerät war beteiligt, und kein echtes Los kam zurück. Das Format ist Version 1.1 von [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC). Die hier beschriebenen Programme können neuer als ihr letztes Release sein: siehe das CHANGELOG jedes Programms.

## Die Zweige

| Zweig | Inhalt |
|---|---|
| `code` | Quellen jedes Softwareprojekts, der Build-Befehl als Text, das Lizenzinventar |
| `firmware` | gebaute Images mit Größe, SHA-256 und Adresse, Programmierschritte, Lizenzinventar |
| `assembly` | Teile, Montageschritte mit Bildern, Anzugsmomente |
| `test` | der Prüfplan: Schritte, Messgeräte, Grenzen, die Firmware zum Prüfen |
| `production` | Lose und Einheiten: Seriennummern, was programmiert und gemessen wurde, Abweichungen |
| `product` | Varianten, Etiketten, Verpackung, Handbücher, Erklärungen, Ersatzteile, Support-Adresse |

Die übrigen Zweige des Projekts (Platine, Fertigungsdaten, Bestückung, CAD, Maschinenprogramme) werden hier nicht wiederholt. Nichts in einem Zweig wird gebaut, ausgeführt oder programmiert, nur weil ein Programm die Datei öffnet. Eine Grenze im Prüfplan ist eine Information: sie erlaubt weder eine Spannung noch eine Bewegung.

## Wo man es macht

| Aufgabe | EH3D-STUDIO mit EH3D-SERVER | EH3D-SUITE-LAUNCHER (ohne Server) | `eh3d-project` von EH3D-COMMON |
|---|---|---|---|
| Zweige schreiben | Formulare für `code`, `firmware`, `assembly`, `test`, `product` | listet sie nur | aus einem Ordner je Zweig |
| Signiertes Paket erzeugen | ja; die Signatur entsteht mit `eh3d-project sign-request` | ja | ja |
| Zweige mit Passwort verschlüsseln | beim Erzeugen des Pakets | nein | `encrypt-branch` |
| Ergebnisse eines Loses importieren | ja, mit dem öffentlichen Schlüssel der Fabrik | ja | ja |
| Ergebnisse ohne geprüfte Signatur annehmen | nicht angeboten | nur mit einer standardmäßig ausgeschalteten Option | nur mit `--accept-unsigned` |

In Studio ist es die Karte **Fertigung** der Seite **Entwurf und Fertigung**. Sie braucht den Schalter `fabrication_enabled` des Servers, der aus ist, bis ein Administrator ihn einschaltet; bis dahin antwortet der Server mit `409 fabrication_off`. Die Telefon-Apps und die Touchscreens haben keinen Fertigungsbereich.

## Wer auf dem Server was sieht

| Aktion | Mindestrolle |
|---|---|
| Zweige sehen, eine Datei daraus laden, sehen, was ein Paket enthielte | Betrachter |
| Datei anlegen, Zweig schreiben, Paket erzeugen und signieren, Ergebnisse prüfen und importieren | Bediener |
| Das Profil `developer` oder ein Paket mit markierten Quellen | Administrator |
| Quellen lesen oder die ganze Datei eines Projekts mit Quellen herunterladen | Administrator |

Ein Token braucht außerdem die Rechte `projects:read` oder `projects:write`, und die Person muss Zugriff auf das Projekt haben. Launcher und Befehlszeile kennen keine Rollen: wer die Datei lesen kann, kann alles darin lesen, was nicht verschlüsselt ist.

## Quellen, Geheimnisse und Lizenzen

* **Quellen** sind `code`, der Entwurf in `cad` und die importierten Originale unter `origin/`. Sie verlassen das Haus nur im Profil `developer` oder wenn eine Person sie für diesen Export von Hand markiert.
* **Geheimnisse** werden beim Schreiben eines Zweigs und beim Erzeugen eines Pakets abgelehnt: private Schlüssel, gespeicherte Passwörter und Token. Eine Prüfung von Namen und Text findet nicht jedes Geheimnis; sieh dir die Dateiliste vor dem Versenden an.
* **Lizenzen:** `firmware` kann nicht ohne sein Inventar hinaus. Eine Komponente mit Copyleft oder unbekannter Lizenz wird in einer Warnung genannt. Das Programm entscheidet nicht, ob du die Quellen anbieten musst.
* **Verschlüsselung:** Namen, Größen und die Liste der Zweige bleiben lesbar. Schicke das Passwort auf einem anderen Weg als die Datei. Der Server verschlüsselt `common`, `firmware` und `production` nicht.
* **Personendaten** sind in `production` nicht erlaubt: Bediener und Stationen sind Codes. Eine Notiz ist freier Text, lies also die erhaltenen Notizen.

## Das Paket für die Fabrik

| Profil | Zweige, die es nimmt |
|---|---|
| `pcb-fab` | `manufacturing`, und `pcb`, wenn du es hinzufügst |
| `assembly` | `manufacturing`, `pnp`, `assembly`, und `pcb`, wenn du es hinzufügst |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` |
| `developer` | alle Zweige, Quellen eingeschlossen |
| `return` | nur `production` (was die Fabrik zurückschickt) |

Ein Profil nimmt nur die Zweige, die das Projekt hat. Das Paket ist eine neue Datei; das Projekt ändert sich nicht. Es wird vor dem Schreiben angezeigt und mit dem Ed25519-Schlüssel des Eigentümers auf dessen Computer signiert. Der geheime Schlüssel wird nie an den Server geschickt, und der Browser fragt nie danach. Gib der Fabrik den öffentlichen Schlüssel (die `.pub`-Datei) auf einem anderen Weg als das Paket.

## Lose und Ergebnisse

Die Fabrik schickt je Los eine Datei zurück, mit ihrem eigenen Schlüssel signiert. Der Eigentümer importiert sie: ein Los eines anderen Projekts wird abgelehnt, eine Rücksendung ohne Signatur, die zum angegebenen Schlüssel passt, wird abgelehnt, und ein vorhandenes Los mit anderem Inhalt wird nur ersetzt, wenn du es sagst. Der Import entfernt die Signatur des Projekts: signiere es neu.

## Was es nicht tut

Es programmiert keine Chips, steuert keine Messgeräte und prüft nicht, ob die Fabrik getan hat, was der Plan sagt. Die Programmierergebnisse sind das, was die Fabrik geschrieben hat. Flashen per Kabel prüft die Signatur eines Images nicht, außer der Chip selbst tut es. Eine Signatur sagt, wer die Datei erzeugt hat, nicht, dass das Produkt sicher ist oder eine Norm erfüllt. Ein Beispiel mit echter Firmware ist der [Fertigungspilot von EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_deu.md); sein Test auf einer Platine steht noch aus.
