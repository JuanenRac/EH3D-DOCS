# Stampa 3D, laser e CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*Traduzione non rivista da un madrelingua.*

**Nulla in questa pagina è stato eseguito su una vera stampante, un vero laser o una vera CNC, e una persona ha visto a schermo le finestre dei programmi PHOENIX, funzionanti bene, senza controllarle voce per voce.** Un file che supera un controllo del programma non è per questo un file sicuro per la vostra macchina.

Esempi svolti: [da un pezzo CAD a un file di stampa 3D](../tutorials/TUTORIAL_CAD_TO_3DP_ita.md) e [una piastra al laser e alla CNC](../tutorials/TUTORIAL_LASER_AND_CNC_ita.md).

## Stampa 3D (EH3D-PHOENIX-3DP, `phoenix-3dp`)

Legge STL, OBJ e 3MF, affetta con un piccolo slicer proprio e scrive G-code per i dialetti Marlin, Klipper, RepRapFirmware e Bambu. I profili delle stampanti vengono da dati pubblici e nessuno è stato provato su una stampante.

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

Una temperatura o una velocità oltre quanto consente il profilo viene rifiutata, non ridotta. `--process draft|standard|fine|strong` sceglie un processo di partenza e `--set "key=value;key=value"` cambia le impostazioni. I collegamenti alle stampanti (Moonraker, OctoPrint, Bambu) sono stati provati solo contro simulatori, e il collegamento diretto a una stampante Bambu ha ogni comando disattivato per impostazione predefinita. Il server può anche osservare le stampanti **in sola lettura** ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_ita.md)).

## Laser (EH3D-PHOENIX-LASER, `phoenix-laser`)

Incide immagini e taglia o riempie disegni SVG, DXF e LBRN2.

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

Impostate potenza, velocità, passate e larghezza del fascio di ogni livello nel file delle impostazioni (`docs/vector-settings.md` di quel repository); `verify` controlla il programma rispetto ai limiti che gli date. Fate prima la griglia di calibrazione su uno scarto. Un laser richiede un involucro, gli occhiali giusti, una ventilazione adatta al materiale e una persona che sorveglia; alcuni materiali sprigionano fumi velenosi e non vanno tagliati. Nessun software della suite sa che cosa c'è sotto il fascio.

## CNC (EH3D-PHOENIX-CNC, `phoenix-cnc`)

La finestra comanda per impostazione predefinita una macchina **simulata**: posizione, movimento manuale, zero, ricerca dell'origine, un programma G-code con pausa e arresto e il suo percorso disegnato sul piano.

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

La macchina simulata accetta solo movimenti rettilinei: archi, cicli fissi e tastatura sono controllati e cronometrati sulla carta, e un programma che li contiene si ferma a quella riga sul simulatore. Una porta seriale viene aperta solo per GRBL, grblHAL o Marlin; tutti sono stati provati solo contro simulatori. L'arresto di emergenza della finestra non è un circuito di sicurezza.

### Controllate prima un programma (EH3D-CAM-DEBUGGER)

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

Riferisce il tempo (un limite superiore), i movimenti rapidi dentro il materiale, i movimenti fuori dal piano, i tagli a mandrino fermo e la testa sopra le staffe. Termina con 1 in caso di allarme e con 3 quando ci sono solo avvisi.

## Da dove vengono i disegni

EH3D-PHOENIX-CAD (`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`) crea contenitori e pezzi; nessun altro programma CAD ha aperto i suoi file e nulla è stato stampato o lavorato a partire da essi. Vedete `docs/EXPORT.md` di quel repository.
