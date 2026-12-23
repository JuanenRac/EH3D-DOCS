# Tutorial: una piastra al laser e alla CNC

Prepara la stessa piccola piastra (con un foro e un riquadro) per un laser con EH3D-PHOENIX-LASER e per una CNC con EH3D-PHOENIX-CNC, controllando ogni programma prima che qualcosa si muova.

*Traduzione senza revisione di un madrelingua.*

**Che cosa è stato verificato:** ogni comando qui sotto è stato eseguito con i pacchetti Windows pubblicati (PHOENIX-LASER 0.2.4, PHOENIX-CNC 0.3.3, CAM-DEBUGGER 0.1.5), su file e simulatori. **Non è stato bruciato né fresato nulla e nessun controllore reale è stato collegato**, nemmeno per la modalità laser `$32=1`.

## Prima di cominciare

Scarica i pacchetti e controllali: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_ita.md) (in inglese). Il pacchetto laser contiene la cartella `examples` usata qui (`plate.svg`, `plate.dxf`, `plate.cfg`, `safety.cfg`); la parte CNC usa anche il suo `plate.dxf`. Esegui i comandi dalla cartella che contiene `examples`, con i programmi nel `PATH` o scritti con il percorso completo.

Un laser richiede una protezione chiusa, occhiali per la sua lunghezza d'onda, aspirazione e una persona che sorveglia. Una CNC richiede le sue protezioni, l'arresto di emergenza e il pezzo ben fissato. Nessun software della suite è un sistema di sicurezza.

## Parte 1: laser

### 1. Modalità laser del controllore

Un controllore GRBL deve essere in modalità laser, `$32=1`, e `$30` deve essere la potenza piena del programma (1000 in `plate.cfg`). Con `$32=0` il raggio può restare acceso a testa ferma. Salva in un file di testo la risposta del controllore a `$$` e controllala (non si invia nulla alla macchina):

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

Con `$32=0` termina con `1` e dice che la modalità laser è spenta. Imposta `$32=1` con il tuo programma di invio; `phoenix-laser grbl laser-mode on` può farlo solo su un controllore con porta di rete (`--address HOST:PORT --confirm-write --confirm-dangerous`) ed è stato provato solo con un simulatore (`--simulator`).

### 2. Quadrati di prova su uno scarto

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

Scrive 12 quadrati, potenze dal 20 all'80 % contro 1000-3000 mm/min. Bruciali su uno scarto del tuo materiale e riporta potenza e velocità scelte negli strati del file `.cfg`.

### 3. Creare il programma

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` dice che cosa fa ogni colore: qui il rosso è tagliato al 90 % e 300 mm/min in due passate, il blu inciso al 25 %. `verify` termina con `verdict: pass`.

Perché `--origin 40,40`: senza, la compensazione del taglio porta il percorso a -0.1 mm, fuori dal piano, e `safety.cfg` vieta inoltre di bruciare in una zona del morsetto da 0 a 25 mm; `verify` dice allora `verdict: FAIL` con i motivi. Metti il tuo piano (`bed_x_mm`, `bed_y_mm`) e le tue zone nel file delle impostazioni.

`plate.cfg` abbassa Z di 0,1 mm a ogni passata di taglio (`focus_step = -0.1`). Togli quella riga se la tua macchina non ha un asse Z comandato dal software.

### 4. Inquadrare, poi bruciare

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang it
```

`frame.nc` percorre il rettangolo del lavoro a laser spento (38,2 x 23,2 mm in 39,9, 39,9). Eseguilo per primo e guarda dove va la testa. `checklist` stampa i passi di un primo avvio che una persona deve spuntare. Poi invia `plate.nc` con il programma che usi per il tuo controllore.

## Parte 2: CNC

### 5. Un programma dal disegno

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` legge 3 percorsi e scrive tagli lungo di essi, profondi 1 mm in due passate da 0,5 mm (`import_depth`, `import_pass`, `import_feed` nelle impostazioni di movimento). La fresa segue la linea stessa: il raggio non è compensato. `--report` termina con `1` e avvisa che si taglia **a mandrino fermo** e che il programma non ha una fine.

### 6. Aggiungere mandrino e fine

Apri `part.nc` in un editor di testo. Metti queste due righe all'inizio:

```text
M3 S10000
G4 P2
```

e queste due alla fine:

```text
M5
M30
```

Salva come `part-run.nc`. Usa la velocità del mandrino adatta al tuo utensile e materiale.

### 7. Controllarlo

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

Il rapporto dice `Nothing looks wrong` ed `eh3d-camdebug` dice `no findings`: 38 x 23 mm, Z da -1 a 5 mm. Aggiungi `--clamp X0,Y0,X1,Y1,ALTEZZA` per ogni morsetto. Questi controlli leggono il file; non conoscono il tuo grezzo né il tuo utensile.

### 8. Provarlo sulla macchina simulata

```bash
phoenix-cnc part-run.nc
```

La finestra comanda una macchina **simulata** finché non le si dà una porta. Premi **Avvia**; **Pausa**, **Riprendi** e **Ferma programma** agiscono sull'esecuzione. Un controllore GRBL reale si sceglie con `--grbl PORTA` (in una build con supporto seriale) e richiede anche `--start-real` insieme a `--start`. Tutti i dialetti dei controllori sono stati provati solo con simulatori. Prima del primo taglio reale: imposta lo zero senza che l'utensile tocchi il pezzo (**Zero XYZ**), fai un giro sopra il grezzo e tieni la mano sull'arresto di emergenza.

## Il programma laser in CAM-DEBUGGER

`eh3d-camdebug check plate.nc --laser --table 300,200` legge anche un programma laser. A causa dei passi in Z di `focus_step` segnala movimenti rapidi sotto la superficie (Z = 0 è preso come il piano superiore del materiale): dipende dai passi di fuoco, quindi valutalo sapendo dov'è il tuo zero Z.
