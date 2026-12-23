# Primi passi, senza nessuna macchina

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*Traduzione non rivista da un madrelingua.*

Questa pagina porta un computer da zero a un primo risultato. Nulla qui muove una macchina.

## 1. Scegliete come ottenere un programma

* **Un pacchetto di release** (non serve un compilatore): scaricatelo, verificatelo e decomprimetelo: [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_ita.md).
* **Dai sorgenti**: servono Git e una toolchain Rust stabile (il README di ogni repository indica la versione più vecchia che funziona). Clonate i repository **uno accanto all'altro nella stessa cartella**, perché diversi prendono codice dai vicini tramite percorso. EH3D-COMMON ed EH3D-CORE-LIBS sono i vicini abituali; ISOCAM richiede GERBERVIEWER, ROUTEPRO richiede DRILLPRO, il server richiede DRILLPRO e ROUTEPRO, e BUNGARD-GUI richiede COMMON, DRILLPRO e ROUTEPRO.

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO` (eseguito in questo repository) elenca e clona ciò che serve a un repository; è stato provato solo su repository di test.

## 2. Guardate un file di scheda

In EH3D-GERBERVIEWER:

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` si apre in qualsiasi browser web. Con un pacchetto di release, sostituite `cargo run --release --` con `eh3d-gerberview`.

## 3. Create percorsi di isolamento

In EH3D-ISOCAM:

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` termina con il codice 1 quando trova un punto in cui l'utensile non passa, e anche quando non ha potuto esaminare parte dello strato.

## 4. Eseguite il programma di foratura sul suo simulatore

In EH3D-DRILLPRO, eseguite `run.bat` (Windows) o `./run.sh` (Linux, macOS). Senza file macchina il lavoro gira sul simulatore integrato. Le schermate classiche usano `Alt` più la lettera evidenziata per aprire un menu; `Esc` torna indietro.

## 5. Aprite una finestra

I programmi compilati con la loro finestra la aprono quando vengono avviati senza argomenti (dai sorgenti: `cargo run --release --features gui`, o il nome del programma a finestra indicato dal README). Una persona ha visto a schermo, funzionanti bene, le finestre di EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (non la sua modifica di sicurezza più recente), EH3D-SUITE-LAUNCHER, EH3D-STUDIO e i programmi PHOENIX (PCB, PNP, CAD, CNC, LASER e 3DP); quelle degli altri programmi non sono state guardate su uno schermo. Vedere una finestra non dice nulla sull'hardware: non è stata usata nessuna macchina, telecamera o stampante. Aspettatevi qualche spigolo. Le lingue sono inglese, spagnolo, tedesco, francese, italiano, giapponese, cinese e portoghese europeo. Cinese e giapponese richiedono un font CJK nel sistema.

## 6. Provate il server con una macchina simulata

Seguite [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_ita.md): una macchina con la connessione `demo` è un simulatore.

## Prima di collegare una macchina vera

Leggete [NODES_AND_SAFETY.md](NODES_AND_SAFETY_ita.md). Poi iniziate con l'arresto di emergenza della macchina a portata di mano, il mandrino senza punta e nessun pezzo sul piano.
