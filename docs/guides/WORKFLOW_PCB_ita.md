# Da una scheda ai file macchina

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*Traduzione non rivista da un madrelingua.*

I passi seguenti concatenano i programmi della suite. Ogni comando viene dalla documentazione del programma stesso, ma **l'intera catena non è mai stata eseguita da capo a fondo, nulla di ciò che si ottiene così è stato fresato, forato, tagliato o assemblato, e nessun altro strumento ha aperto i file Gerber e di foratura di PHOENIX-PCB.** Controllate ogni file prima del passo successivo. Sostituite i nomi in maiuscolo con i vostri.

Un esempio svolto con una piccola scheda è nel [tutorial da un PCB ai programmi Bungard](../tutorials/TUTORIAL_PCB_TO_BUNGARD_ita.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. La scheda

EH3D-PHOENIX-PCB (`phoenix`) ha un proprio editor, legge progetti EAGLE e KiCad (lettori prototipo) e controlla una scheda. I suoi tutorial, nelle otto lingue, sono in `docs/tutorials/` di quel repository; iniziate da [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). Le schede di un altro strumento di progettazione possono passare al passo 3 con i file Gerber ed Excellon che quello strumento scrive.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` scrive un file Gerber X2 per ogni livello (`NN_<layer>.gbr`), `drill_pth.drl` e `drill_npth.drl`, `placement.csv`, `bom.csv` e `manifest.json` con lo SHA-256 di ogni file. Rilegge i file prima di scriverli e non sostituisce mai un file esistente. Dettagli: `docs/EXPORT.md` di quel repository.

## 2. Guardate prima di tagliare

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Guardate l'immagine: dimensioni in millimetri, fori dentro il rame, strati uno sull'altro, lati specchiati.

## 3. Isolamento del rame (EH3D-ISOCAM)

**Una sola origine per tutti i file.** ISOCAM sposta un plot (`.plt`) perché nessuna coordinata sia negativa e lascia il file di foratura dov'è, e una scheda di KiCad ha di solito la Y negativa: il contorno verrebbe tagliato spostato rispetto ai fori. Dia gli stessi `--offset-x-mm` e `--offset-y-mm` a `isolate`, `drills` (passo 4) e `route` (passo 5), abbastanza grandi da rendere positive tutte le coordinate, e aggiunga `--hpgl-shift-negative no` a ogni plot. Il [tutorial](../tutorials/TUTORIAL_PCB_TO_BUNGARD_ita.md) calcola i numeri per la sua scheda.

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

L'uscita è G-code per `.nc`, HP-GL per `.plt` e DXF per `.dxf`. I diametri degli utensili, la profondità, l'avanzamento e la specchiatura del lato inferiore sono impostazioni: `eh3d-isocam config` le mostra tutte con il valore predefinito, e `--config FILE` o un'opzione con lo stesso nome le cambia. ISOCAM non asporta il rame tra i percorsi a meno che non lo chiediate (`rubout-area`).

## 4. Foratura (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan` (come `routepro-plan` più sotto) non è nei pacchetti delle release: eseguitelo da una copia dei sorgenti con `cargo run --release --bin drillpro-plan -- holes.ncd`. Calcola il lavoro sulla carta con gli stessi fori, utensili e file macchina usati da un avvio (`--data DIR` è la cartella con la tabella utensili e la configurazione), e riferisce fin dove arriva ogni asse. Un file di foratura che non dice come sono scritti i suoi numeri viene rifiutato finché non scegliete (`--drill-format`). Confrontate il numero di fori e le dimensioni del riquadro con la scheda. Poi aprite il file in `drillpro`; senza file macchina gira sul simulatore.

## 5. Contornatura (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO legge HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR`; gli altri comandi sono contati e ignorati). Profondità, passate e avanzamenti di ogni penna sono nella sua tabella utensili. `eh3d-isocam route` ha già spostato il contorno verso l'esterno del raggio della fresa (`route_tool_mm`, 1 mm per impostazione predefinita), quindi con il suo plot non metta `cutter_mm` nel file macchina: ROUTEPRO sposterebbe il percorso una seconda volta e la scheda uscirebbe più grande. `cutter_mm` serve solo per un contorno disegnato alla sua misura reale. EH3D-BUNGARD-GUI apre file di foratura e HP-GL, e contorni Gerber e DXF, ed esegue entrambi i tipi di lavoro.

## 6. Un piano non piatto

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` corregge Z con una mappa delle altezze e rifiuta gli archi a meno che non si indichi `--arcs cut`. Le mappe fatte finora vengono da una sonda simulata (`eh3d-autolevel demo-map`); nessun piano reale è stato misurato.

## 7. Stencil per pasta saldante (EH3D-STENCILCAM)

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` segnala le aperture che non rilascerebbero la pasta. L'uscita è G-code per un laser o HP-GL per un plotter. La larghezza di taglio (kerf) del vostro laser va misurata e indicata (`--kerf`). Nessuno stencil è stato tagliato.

## 8. Posizionamento dei componenti (EH3D-PHOENIX-PNP)

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

Legge file di posizione di KiCad e tabelle CSV; eseguite prima `parts` e controllate che abbia capito il vostro, compresa la rotazione dei componenti del lato inferiore. La tabella degli alimentatori la scrivete voi (il repository ha esempi). Tutto gira su una macchina simulata: il programma non comanda nessuna macchina e non ha telecamera.

## Lo stesso lavoro dentro un progetto

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` e `eh3d-stencilcam project convert FILE.eh3d` lavorano sul lavoro contenuto in un progetto `.eh3d`, conservano i risultati nel proprio ramo e segnalano quando il lavoro è cambiato nel frattempo ([PROJECT_FILE.md](../PROJECT_FILE.md)).
