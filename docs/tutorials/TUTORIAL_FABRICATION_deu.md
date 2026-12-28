# Tutorial: vom Entwurf zur Fabrik und zurück

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

Du nimmst ein erfundenes Produkt, ein kleines Anzeigepanel, packst in eine `.eh3d`-Datei, was eine Fabrik braucht, erzeugst das signierte Paket, spielst die Fabrik und importierst, was zurückkommt. Lies zuerst die [Anleitung zur Fertigung](../guides/FABRICATION_deu.md).

**Was geprüft wurde:** die Schritte liefen auf einem Computer mit `eh3d-project`, gebaut aus dem Hauptzweig von EH3D-COMMON, mit dem Beispiel im Ordner [fabrication_example](fabrication_example/), und `validate.py` von EH3D-SPEC akzeptiert die drei dort abgelegten Pakete. **Keine Fabrik, kein Chip, kein Programmiergerät und kein Messgerät war beteiligt. Das zurückkommende Los ist erfunden.** Das Firmware-Image ist kein Programm.

## Bevor du beginnst

Du brauchst git, Rust und Python 3.12 oder neuer. Das letzte Release von EH3D-COMMON kann älter sein als diese Befehle, baue das Programm deshalb aus dem Hauptzweig:

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

Das Programm liegt dann in `EH3D-COMMON/target/release` (oder in deinem gemeinsamen target-Ordner). Kopiere die Ordner `code`, `firmware`, `assembly`, `test`, `product` und `factory` aus `fabrication_example` in einen neuen leeren Ordner neben `EH3D-SPEC` und arbeite dort. Schlüssel und Pakete bleiben in diesem Ordner; veröffentliche die `.key`-Dateien nicht.

## 1. Das Projekt anlegen

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

`validate` endet ohne Fehler. `list` zeigt die fünf Zweige. Sieh dir `firmware/firmware.json` an: es nennt das Image mit Größe und SHA-256, und sein `fuse`-Schritt ist als unumkehrbar markiert, ein Programm, das Chips programmiert, muss also bei jeder Einheit eine Person fragen.

## 2. Das Paket für die Fabrik erzeugen

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` fragt nach einem Passwort für den Schlüssel. Das erste `export` zeigt nur die Dateien, die hinausgingen, und endet mit Code 3; geschrieben wird nichts. Lies die Liste: das Profil `ems` nimmt `firmware`, `assembly`, `test` und `product`, nicht `code`. Es warnt, dass `example-bootloader` Copyleft ist: ob du seine Quellen anbieten musst, entscheidest du. Schicke `factory.eh3d` an die Fabrik und `owner.key.pub` auf einem anderen Weg.

## 3. In der Fabrik

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

Die Fabrik prüft zuerst deine Signatur und entnimmt dann die Images und den Prüfplan. Trage die Kennung, die `info` in der ersten Zeile in Klammern zeigt, in `factory/lots/lot-001/lot.json` anstelle von `@PROJECT_ID@` ein. `units.jsonl` und `issues.jsonl` enthalten die erfundenen Ergebnisse: eine Einheit besteht, eine fällt durch.

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

Die Fabrik signiert mit ihrem eigenen Schlüssel und schickt `return.eh3d` und `factory.key.pub` zurück. Die Rücksendung enthält `production` und nichts von deinem Entwurf.

## 4. Die Ergebnisse importieren

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

Der erste Befehl zeigt das Los, seine Einheiten, die Signatur und die Notiz zum Fehler und endet mit Code 3. Der zweite importiert. Ohne `--pubkey` wird nichts importiert. Verwende `--accept-unsigned` nicht mit echten Ergebnissen. Der Import entfernt eine Signatur des Projekts, signiere es also neu.

## Dasselbe mit Fenster oder Server

In EH3D-STUDIO, mit eingeschaltetem `fabrication_enabled` in EH3D-SERVER, öffne **Entwurf und Fertigung** und die Karte **Fertigung**: wähle die Datei eines Projekts, bearbeite die Zweige und exportiere das Paket. Studio speichert die Anfrage des Servers als `prepare.json`, und du signierst sie auf deinem Computer:

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

Gib dann `sign.json` an Studio zurück, und es lädt das signierte Paket herunter. Siehe [ein vorbereitetes Paket signieren](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md). Ohne Server erledigt EH3D-SUITE-LAUNCHER dasselbe mit seinem Fenster oder seiner Befehlszeile (er bearbeitet die Zweige nicht):

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## Was dies nicht beweist

Eine gültige Datei ist kein gutes Produkt. Die Prüfungen belegen, dass die Dateien so ankamen, wie sie geschrieben wurden, und dass sie mit dem von dir angegebenen Schlüssel signiert wurden. Nichts davon programmiert einen Chip oder wendet eine Grenze des Prüfplans an. Ein echtes Beispiel mit Firmware, noch nicht auf einer Platine erprobt, ist der [Pilot von EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_deu.md).
