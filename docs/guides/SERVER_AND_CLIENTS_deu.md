# Der Server und seine Clients

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

EH3D-SERVER verwaltet Benutzer, Maschinen und Aufträge, führt Aufträge auf den Maschinen aus und sagt jedem Client, wie sie laufen. Er ist optional. **Er wurde gegen einen Simulator getestet; keine Maschine wurde darüber betrieben, und er wurde nicht so auf einem echten CM5 installiert, wie diese Seiten es beschreiben.** Die Referenzdokumente liegen in jenem Repository: `docs/DEPLOY.md` (Installation), `docs/API.md` (Verhalten), `docs/openapi.yaml` (Routen) und `docs/AUTH.md` (Anmeldungen).

## 1. Starten

Nehmen Sie das Paket für Ihr System ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_deu.md)) oder bauen Sie ihn neben EH3D-DRILLPRO und EH3D-ROUTEPRO mit `cargo build --release`. Kopieren Sie `server.cfg.example` nach `server.cfg` und starten Sie `eh3d-server`. Standardmäßig lauscht er auf `127.0.0.1:18200`: **nur dieser Rechner erreicht ihn**. `eh3d-server --check` prüft die Einstellungen ohne zu starten.

Um ihn aus einem Release als Dienst auf einem Raspberry Pi CM5 zu installieren, folgen Sie [der Server auf einem CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_deu.md).

## 2. Den Administrator anlegen

Solange der Server keinen Benutzer hat, gibt er auf seiner Konsole einen Einrichtungscode aus.

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

Die Web-Oberfläche (unten) tut dasselbe über ein Formular. Rollen: Ein **viewer** liest; ein **operator** bereitet außerdem Aufträge vor, startet und bestätigt sie (eine Maschine anzuhalten steht jeder Anmeldung offen, Schritt 5); ein **administrator** verwaltet zusätzlich Benutzer, Tokens und Maschinen.

## 3. Eine Maschine hinzufügen

Eine Maschine sagt mit `connection.kind`, wie sie erreicht wird:

| Art | Was es ist | Aufträge |
|---|---|---|
| `demo` | ein Simulator | Bohren, Konturfräsen, G-Code |
| `node` | eine Bungard CCD über EH3D-NODE-BUNGARD (Adresse und Token des Knotens) | Bohren, Konturfräsen |
| `grbl` | eine GRBL-Steuerung an einer seriellen Schnittstelle des Serverrechners; braucht einen mit `--features serial` gebauten Server (die Release-Pakete sind so gebaut) | G-Code |

Beginnen Sie mit `demo`. Ein Auftrag wird zuerst als **ready** (bereit) gehalten; er startet nie von selbst. Wenn er auf eine Antwort wartet (Werkzeugwechsel, Bestätigung vor dem Einschalten von Spindel oder Laser), beantwortet sie jemand.

## 4. Die Web-Oberfläche (EH3D-STUDIO)

Entpacken Sie das Studio-Paket in einen Ordner, setzen Sie `studio_dir` in `server.cfg` auf diesen Ordner und starten Sie neu. Öffnen Sie die Adresse des Servers in einem Browser (`http://127.0.0.1:18200/`).

## 5. Stationen: wer eine Maschine starten darf

Mit eingeschaltetem `auth_start_needs_station` (Vorgabe) startet, bestätigt, setzt fort oder genehmigt nur eine Anmeldung an einer **registrierten Station** den Auftrag einer Maschine, die sich bewegt; jede andere Anmeldung wird wie ein Telefon behandelt. Ein Administrator registriert eine Station in der Karte Stations der Seite Security in Studio (oder mit `POST /api/v1/auth/stations`); ihr Schlüssel, der mit `eh3dst_` beginnt, wird einmal angezeigt. **Jede Anmeldung darf eine Maschine anhalten**, unabhängig von Rolle oder Station. Auch die Handy-Apps bieten das Anhalten jeder Anmeldung an: die Taste, die alle Maschinen anhält, und das Anhalten einer Maschine oder ihres Auftrags. Die einzige Ausnahme ist eine Maschine eines Plugins ohne eigenen Stopp-Weg, deren Auftrag nur ein Bediener abbrechen kann; die App verweist einen Betrachter dann auf das Anhalten aller Maschinen.

## 6. Programme des Rechners

Legen Sie für jedes Programm ein Token an (`POST /api/v1/tokens`; einmal angezeigt; es gilt 90 Tage, wenn Sie nichts anderes angeben). Ein Programm, das Maschinenaufträge startet, braucht den Geltungsbereich `jobs:start` ausdrücklich.

Schreiben Sie in DRILLPRO, ROUTEPRO und BUNGARD-GUI in die Maschinendatei:

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

Die anderen Programme (ISOCAM, STENCILCAM, AUTOLEVEL, CAM-DEBUGGER, PHOENIX-Programme) haben eigene Einstellungen `server_address`, `server_token` und `server_machine`, meist um Ergebnisse auf dem Server zu speichern oder Aufträge zu senden. Ihre READMEs listen die Einstellungen auf.

## 7. Telefone und Touchscreens

* **EH3D-ANDROID-CONTROL**: Geben Sie die Adresse des Servers und den Port 18200 ein und melden Sie sich an. Es zeigt Maschinen und Aufträge, hält einen Auftrag an (zweimal nachgefragt), bereitet Aufträge vor und beantwortet Fragen. Eine frühe Version wurde auf einem Telefon installiert und ausprobiert; keine Version wurde gegen einen echten Server ausprobiert.
* **EH3D-IOS-CONTROL**: dieselben Regeln, portiert; die App wurde weder gebaut noch ausgeführt.
* **EH3D-NODE-BUNGARD-HMI und EH3D-NODE-HMI-GUI**: Touchscreens, die Clients des Servers sind; ihre Firmware ist auf keinem Modul gelaufen.

Standardmäßig können Telefone keine Maschine starten (Schritt 5).

## 8. Von anderen Rechnern aus erreichen

Setzen Sie `listen = 0.0.0.0:18200` oder schalten Sie `network_open` ein, nachdem Sie den Administrator am Serverrechner selbst angelegt haben. Der Server macht selbst kein HTTPS: Setzen Sie einen Proxy davor (`docs/DEPLOY.md` von EH3D-SERVER, Abschnitt HTTPS) und lassen Sie ihn in Ihrem eigenen Netz oder einem VPN. Ohne HTTPS werden Passwörter im Klartext übertragen. Öffnen Sie ihn nicht ins Internet.

## 9. Optionales, alles standardmäßig aus

3D-Drucker nur lesend beobachten (`printers_enabled`), die Bestückungsknoten (`pnp_nodes_enabled`), Updates aus Studio (`updates_dir`), den Server im Netz ankündigen (`mdns_announce`). `server.cfg.example` beschreibt jeden Schlüssel, und Studio zeigt sie mit ihrem Risiko. Sichern Sie `data_dir`: Es ist das gesamte Gedächtnis des Servers.
