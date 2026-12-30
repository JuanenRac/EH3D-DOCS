# Ein Release installieren und den Download prüfen

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*Übersetzung ohne Prüfung durch Muttersprachler.*

## Was ein Release enthält

| Datei | Was sie ist |
|---|---|
| das Paket | ein Programm (`.zip` für Windows, `.tar.gz` für Linux und macOS), ein Firmware-Image (`.bin`), die Android-App (`.apk`), die Seiten von Studio oder ein Quellcode-Archiv |
| `<package>.sha256` | die SHA-256-Summe dieses Pakets: sie zeigt, dass die Datei vollständig angekommen ist |
| `<package>.sig` | eine OpenSSH-Signatur dieses Pakets: sie zeigt, wer es gemacht hat (die Android-App hat keine eigene, das Protokoll signiert sie) |
| `eh3d-release.json` | das Protokoll: Repository, Version und jede Datei mit Architektur, Größe und SHA-256 |
| `eh3d-release.json.sig` | die Signatur des Protokolls |
| `SHA256SUMS` | in vielen Releases, nicht in allen: die SHA-256-Summen der übrigen Dateien des Releases in einer Liste |

Jedes Paket hat seine eigene `.sha256`, und das Protokoll führt alle auf. `SHA256SUMS` ist nicht signiert: Wie eine `.sha256` zeigt es nur, dass eine Datei vollständig angekommen ist, und ersetzt deshalb nicht die Prüfung der Signaturen unten. Releases, die vor Einführung des Protokolls veröffentlicht wurden, haben nur die `.sha256` und `.sig` jeder Datei.

## Welches Paket

| Sie haben | Nehmen Sie die Datei, die endet auf |
|---|---|
| Windows 64 Bit (32 Bit) | `windows-x86_64.zip` (`windows-x86.zip`) |
| Linux auf einem PC | `linux-x86_64.tar.gz` |
| Linux auf einem CM5 oder anderem ARM 64 | `linux-aarch64.tar.gz` (für den Server veröffentlicht) |
| macOS auf Apple Silicon (Intel) | `macos-arm64.tar.gz` (`macos-x86_64.tar.gz`) |
| einen Knoten oder Touchscreen | `-complete.bin` für das erste Flashen per Kabel, `-app.bin` für ein Update über die Oberfläche des Knotens; der Name sagt auch, welche Platine (`s3-eth`, `s3-wifi`, `p4`) |

Nicht jedes Repository veröffentlicht jedes System. DRILLPRO und ROUTEPRO veröffentlichen außerdem `console`-Pakete, die im Terminal laufen.

## Prüfen

1. Legen Sie das Paket und die vier anderen Dateien in einen Ordner.
2. Speichern Sie den öffentlichen Schlüssel der Releases in einer Datei namens `allowed_signers`. Die zu speichernde Zeile und ihr Fingerabdruck stehen in [RELEASE_KEY.md](../RELEASE_KEY.md). Nehmen Sie sie aus diesem Repository, nicht aus dem heruntergeladenen Ordner.
3. Der einfache Weg, mit Python und `ssh-keygen`, aus einer Kopie dieses Repositorys:

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS` (Exit-Code 0) bedeutet, dass jede Datei im Ordner belegt ist: Sie passt zu ihrer `.sha256`, ihre `.sig` ist eine gültige Signatur des Schlüssels und sie stimmt mit dem signierten Protokoll überein. Eine Datei, für die nichts bürgt (zum Ordner hinzugefügt, oder ein Ordner darin), wird genannt und lässt die Prüfung scheitern. Eine Datei, die das Protokoll nennt und die nicht im Ordner liegt, ergibt mit `--dir` nur eine Warnung (`WARNING`) und lässt die Prüfung mit `--repo` und `--all` scheitern. Exit-Code 1 bedeutet, dass etwas nicht stimmt, und jede Zeile sagt was; 2 ist eine falsche Benutzung.

4. Von Hand, unter Linux oder macOS:

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

Unter Windows PowerShell, die keine `<`-Umleitung kennt:

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

Die Antwort muss `Good "eh3d-release" signature` lauten. Öffnen Sie dann `eh3d-release.json` und prüfen Sie, dass es das gewünschte Repository und die gewünschte Version nennt sowie Ihre Datei mit ihrer SHA-256. Wenn etwas nicht passt, führen Sie die Datei nicht aus.

Die Signatur wird von Ihnen geprüft, nicht vom Betriebssystem: Es ist kein Code-Signing-Zertifikat von Windows oder macOS.

## Installieren

Ein Desktop-Programm braucht kein Installationsprogramm: Entpacken Sie das Archiv in einen eigenen Ordner und starten Sie das Programm darin. Halten Sie die Dateien des Ordners zusammen (manche Pakete bringen neben dem Programm eine Bibliothek für PDF-Dateien, Konfigurationsbeispiele oder Anleitungen mit).

* **Server und Web-Oberfläche**: [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_deu.md) und `docs/DEPLOY.md` von EH3D-SERVER.
* **Android-App**: Prüfen Sie den Ordner wie oben und installieren Sie dann die `.apk`, wobei Sie die Installation aus dieser Quelle erlauben. Ein Update lässt sich nur über die alte App installieren, wenn beide mit demselben Android-Schlüssel signiert sind.
* **iPhone-App**: Es gibt kein Paket zum Installieren; sie muss auf einem Mac mit Xcode gebaut werden und wurde noch nie als ganze App gebaut oder ausgeführt.
* **Firmware der Knoten**: [NODES_AND_SAFETY.md](NODES_AND_SAFETY_deu.md). Kein Image ist auf einer Platine gelaufen.

## Updates

Wie CM5, Entwicklungs-PC und moderne Oberfläche aktualisiert werden, steht in [UPDATING.md](../UPDATING.md), das Arbeiten aus einem Ordner mit Releases ohne GitHub in [LOCAL_WORK.md](../LOCAL_WORK.md). Nichts davon hat bisher eine echte Installation aktualisiert.
