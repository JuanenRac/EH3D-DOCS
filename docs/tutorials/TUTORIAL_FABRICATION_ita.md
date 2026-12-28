# Tutorial: dal progetto alla fabbrica e ritorno

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

Prendi un prodotto inventato, un piccolo pannello indicatore, metti in un file `.eh3d` ciò che serve a una fabbrica, crei il pacchetto firmato, fai la parte della fabbrica e importi ciò che torna. Leggi prima la [guida alla fabbricazione](../guides/FABRICATION_ita.md).

**Cosa è stato controllato:** i passi sono stati eseguiti su un computer con `eh3d-project` compilato dal ramo principale di EH3D-COMMON, sull'esempio della cartella [fabrication_example](fabrication_example/), e `validate.py` di EH3D-SPEC accetta i tre pacchetti che vi si trovano. **Nessuna fabbrica, chip, programmatore o strumento ha partecipato. Il lotto che torna è inventato.** L'immagine firmware non è un programma.

## Prima di iniziare

Servono git, Rust e Python 3.12 o successivo. L'ultima release di EH3D-COMMON può essere più vecchia di questi comandi, quindi compila il programma dal ramo principale:

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

Il programma si trova allora in `EH3D-COMMON/target/release` (o nella tua cartella target condivisa). Copia le cartelle `code`, `firmware`, `assembly`, `test`, `product` e `factory` di `fabrication_example` in una nuova cartella vuota accanto a `EH3D-SPEC`, e lavora lì. Chiavi e pacchetti restano in quella cartella; non pubblicare i file `.key`.

## 1. Creare il progetto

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

`validate` termina senza errori. `list` mostra i cinque rami. Guarda `firmware/firmware.json`: nomina l'immagine con dimensione e SHA-256, e il suo passo `fuse` è segnato come irreversibile, quindi un programma che programma chip deve chiedere a una persona per ogni unità.

## 2. Creare il pacchetto per la fabbrica

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` chiede una password per la chiave. Il primo `export` mostra solo i file che uscirebbero e termina con codice 3; non scrive nulla. Leggi l'elenco: il profilo `ems` prende `firmware`, `assembly`, `test` e `product`, e non `code`. Avvisa che `example-bootloader` è copyleft: se devi offrirne i sorgenti lo decidi tu. Invia `factory.eh3d` alla fabbrica e `owner.key.pub` per un'altra via.

## 3. In fabbrica

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

La fabbrica controlla prima la tua firma, poi estrae le immagini e il piano di prova. Scrivi l'identificativo che `info` mostra tra parentesi nella prima riga in `factory/lots/lot-001/lot.json`, al posto di `@PROJECT_ID@`. `units.jsonl` e `issues.jsonl` contengono i risultati inventati: un'unità passa e una fallisce.

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

La fabbrica firma con la propria chiave e restituisce `return.eh3d` e `factory.key.pub`. Il ritorno contiene `production` e nulla del tuo progetto.

## 4. Importare i risultati

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

Il primo comando mostra il lotto, le sue unità, la firma e la nota del difetto, e termina con codice 3. Il secondo importa. Senza `--pubkey` non si importa nulla. Non usare `--accept-unsigned` con risultati reali. L'importazione toglie una firma del progetto, quindi firmalo di nuovo.

## Lo stesso con una finestra o un server

In EH3D-STUDIO, con `fabrication_enabled` acceso in EH3D-SERVER, apri **Progettazione e produzione** e la scheda **Fabbricazione**: scegli il file di un progetto, modifica i rami ed esporta il pacchetto. Studio salva la richiesta del server come `prepare.json` e la firmi sul tuo computer:

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

Poi restituisci `sign.json` a Studio, che scarica il pacchetto firmato. Vedi [firmare un pacchetto preparato](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md). Senza server, EH3D-SUITE-LAUNCHER fa lo stesso con la sua finestra o la riga di comando (non modifica i rami):

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## Cosa questo non dimostra

Un file valido non è un buon prodotto. I controlli dimostrano che i file sono arrivati come scritti e che sono stati firmati con la chiave indicata. Nulla di questo programma un chip o applica un limite del piano di prova. Un esempio reale su firmware, non ancora provato su scheda, è il [pilota di EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_ita.md).
