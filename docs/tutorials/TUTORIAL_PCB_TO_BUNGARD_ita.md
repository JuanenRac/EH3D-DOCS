# Tutorial: da un circuito stampato ai programmi Bungard

Porta una piccola scheda (30 mm per 20 mm, due resistenze, un via) dal file di progetto ai file che caricano EH3D-DRILLPRO ed EH3D-ROUTEPRO: fori, percorsi di isolamento e contorno.

*Traduzione senza revisione di un madrelingua.*

**Che cosa è stato verificato:** ogni comando qui sotto è stato eseguito con i pacchetti Windows pubblicati (PHOENIX-PCB 0.3.0, GERBERVIEWER 0.1.6, ISOCAM 0.2.7, DRILLPRO 0.3.1, ROUTEPRO 0.2.8), e i tre file sono stati caricati nei due programmi Bungard senza macchina. **Non è stato forato, fresato né tagliato nulla.** Nessun lavoro completo della suite è girato su una macchina Bungard.

## Prima di cominciare

* Scarica i pacchetti e controllali: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_ita.md) (in inglese). Avvia ogni programma dalla cartella in cui l'hai decompresso o indica il percorso completo. In Windows PowerShell un programma nella cartella corrente si scrive `.\nome`.
* La scheda di esempio è `examples/tutorials/kicad/demo.kicad_pcb` del repository EH3D-PHOENIX-PCB, con il file di regole `examples/tutorials/rules_relaxed.json`. Non sono nel pacchetto pubblicato: prendili dal repository. I comandi presumono che siano nella cartella di lavoro.

## 1. Controllare la scheda e scrivere i file di produzione

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` stampa `Confirmed: 0` e `Inconclusive: 0`. `export` scrive dieci file nella nuova cartella `fab`, tra cui `02_f_cu.gbr` (rame superiore), `06_edge_cuts.gbr` (contorno), `drill_pth.drl` (fori metallizzati) e `manifest.json`.

## 2. Guardare prima di tagliare

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` dice che i fori sono dentro il rame (con un solo strato di rame non c'è nulla da allineare). Non includere il contorno in `check`: confronta i centri degli strati, e un rame non centrato nella scheda lo fa fallire. Apri `view.svg` in un browser e controlla dimensioni, fori e lati speculari.

## 3. Una sola origine per tutti i file

La scheda esportata ha coordinate Y negative (da 0 a -20). Sposta tutte le uscite di ISOCAM della stessa quantità, così sono positive e condividono l'origine:

```text
--offset-x-mm 5 --offset-y-mm 25
```

La scheda va allora da X 5 a 35 mm e da Y 5 a 25 mm. Per un tracciato (`.plt`) aggiungi anche `--hpgl-shift-negative no`. **Senza, ISOCAM sposta il tracciato per conto suo e non coincide più con il file di foratura.**

## 4. Percorsi di isolamento

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` risponde `the tool fits between every piece of copper`. Il risultato è un file HP-GL per ROUTEPRO: 8 percorsi, penna `SP1` per la prima passata e `SP2` per la seconda. L'utensile è da 0,2 mm (`fine_tool_mm`); `eh3d-isocam config` elenca tutte le impostazioni con il valore predefinito. Uno strato inferiore va specchiato (impostazione `mirror`); questo esempio ha solo lo strato superiore. Per una macchina a codice G scrivi `iso.nc` e controllalo con `eh3d-isocam simulate iso.nc`.

## 5. Fori e contorno

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` contiene 3 fori: `T1` (0,3 mm, il via) e `T2` (0,8 mm, due piazzole). `outline.plt` è un percorso, già spostato verso l'esterno del raggio di una fresa da 1 mm (`route_tool_mm`). Quindi non impostare `cutter_mm` nel file macchina di ROUTEPRO: il percorso si sposterebbe due volte.

## 6. Foratura: EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang it
```

Senza file macchina il lavoro gira nel simulatore integrato. La schermata principale mostra `Totale 00003`, il nome del file, X da 15.01 a 24.99 e Y da 13.00 a 15.01 mm. La lettera evidenziata di ogni etichetta preme il suo pulsante. Prima di una scheda vera:

* **Offset** (due campi, e il pulsante **Offset** per impostarli muovendo la testa): dove si trova sul piano l'origine dei tuoi file. Il pacchetto parte da 2,50 mm.
* **Basetta** (sotto Z): spessore della scheda. Il pacchetto parte da 1,00; scrivi 1,60 per una scheda normale. **Supporto** è la lastra di sacrificio sotto.
* **Utensili**: la tabella degli utensili. La riga `01` è il `T1` del file e la riga `02` il `T2`; i numeri non sono diametri. Nel pacchetto entrambe le righe hanno una **Corsa** (quanto la punta va oltre la scheda) di 0.0: imposta quella che serve alle tue punte e controlla **Avanz.** e **Mandr.**.
* **Config.**: i limiti sono le dimensioni reali del tuo piano.
* **Avvia**: il programma chiede `Avviare il mandrino?` (**Attenzione**) e poi mostra **Cambio utensile** per ogni utensile. `Esc` apre **INTERROTTO / Come proseguire?** con **Cont.** e **Annulla**.

Il pulsante **Carica** apre un altro file. `drillpro-console` disegna le stesse schermate in un terminale.

## 7. Isolamento e contorno: EH3D-ROUTEPRO

ROUTEPRO prende la profondità di ogni penna dalla sua tabella: la penna `SP1` taglia con la riga `01`. **Nella tabella del pacchetto le righe 01 e 02 tagliano a 1,8 mm in due passate: con quella tabella l'isolamento segherebbe la scheda.** Crea per l'isolamento una cartella con una propria copia di `ROUTEPRO.RTD` e `ROUTEPRO.RCF`:

1. Copia i due file in una nuova cartella `iso-tools`.
2. In `iso-tools/ROUTEPRO.RTD` cambia le righe `01` e `02` in `0.1 01 0500 0200 60000` (profondità, passate, avanzamento, avanzamento in discesa, mandrino) mantenendo il numero all'inizio di ogni riga. Sono valori di partenza per una prova su uno scarto, non una ricetta collaudata.

```bash
routepro iso.plt --data iso-tools --lang it
routepro outline.plt --lang it
```

La prima schermata mostra `Totale 00008`, la seconda `Totale 00001` con X da 4.50 a 35.50 e Y da 4.50 a 25.50 mm: la scheda ingrandita del raggio della fresa. Imposta **Offset** e **Basetta** come in DRILLPRO, controlla **Utensili** e premi **Avvia**. Il contorno usa la riga `01` della tabella normale (1,8 mm, due passate).

Un ordine sensato alla macchina è fori, isolamento, contorno, senza muovere la scheda nel frattempo.

## Prima di una macchina vera

I programmi partono in simulazione. La macchina vera si sceglie nel file `machine.cfg` (copia `machine.cfg.example`) e da quel momento **Avvia muove la macchina**. Leggi `GUIDE_ita.txt` del pacchetto e [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_ita.md). Prova prima senza utensile nel mandrino e con la mano vicino all'interruttore: i programmi non sono un sistema di sicurezza. Il protocollo seriale ha mosso gli assi di una Bungard CCD MTC; nessun lavoro di foratura o fresatura vi è girato.
