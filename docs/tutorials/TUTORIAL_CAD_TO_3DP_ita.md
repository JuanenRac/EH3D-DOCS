# Tutorial: da un pezzo CAD a un file di stampa 3D

Crea un contenitore per elettronica con EH3D-PHOENIX-CAD, dividilo in una vaschetta e un coperchio piatto e trasformali in codice G con EH3D-PHOENIX-3DP.

*Traduzione senza revisione di un madrelingua.*

**Che cosa è stato verificato:** ogni comando qui sotto è stato eseguito con i pacchetti Windows pubblicati (PHOENIX-CAD 0.2.2, PHOENIX-3DP 0.1.9). **Non è stato stampato nulla**, nessun profilo di stampante è stato provato su una stampante e nessun altro CAD o slicer ha aperto i file.

## Prima di cominciare

Scarica i due pacchetti e controllali: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_ita.md) (in inglese). Avvia ogni programma dalla sua cartella o con il percorso completo (in Windows PowerShell, `.\nome`). Tutti i comandi accettano `--lang en|es|de|fr|it|ja|zh|pt`; qui si usa `en` perché i messaggi citati siano esatti.

## 1. Creare un progetto

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

I modelli sono `box`, `plate`, `frame` e `assembly`. Il contenitore misura 104 x 64 x 35 mm fuori e 100 x 60 x 30 mm dentro, con porta USB, feritoia, angoli arrotondati, quattro colonnine e coperchio. `check` elenca ogni passo come `valid` e dice `It fits` con lo spazio che resta intorno alla scheda.

## 2. Cambiare una misura

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` e `width` sono le misure interne in millimetri. Metti le tue e ripeti `check`. Il tutorial mantiene 100 e 60.

## 3. Togliere il passo del coperchio

Con il coperchio, lo STL esportato è **un unico corpo chiuso**: il coperchio è unito al contenitore. Per stampare la vaschetta aperta, salva una variante senza coperchio e applicala:

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` salva il progetto con il passo `lid` soppresso.

## 4. Esportare e tagliare in due

La parete superiore comincia a Z = 32 mm (2 mm di fondo e 30 mm di interno). Esporta lo STL e taglialo lì:

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` misura 104 x 64 x 32 mm e `lid-flat.stl` 104 x 64 x 3 mm; entrambi terminano con `Printable: closed, wound the same way everywhere and holds volume`. **Il coperchio ottenuto così è una piastra liscia: senza fori per le viti e senza labbro di centraggio.** Un file esistente non viene sovrascritto se non aggiungi `--overwrite`.

Nella finestra (`eh3d-phoenix-cad box.phoenixproj`) la stessa esportazione è nel menu **Esporta**.

## 5. Scegliere la stampante e verificare lo spazio

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

La stampante è un nome dell'elenco; usa la tua. `printers` segnala i profili non verificati.

## 6. Affettare

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

I processi sono `draft`, `standard`, `fine` e `strong`; `--set "key=value;key=value"` cambia singole impostazioni e `--filament ID` sceglie un filamento dell'elenco. In questo esempio la vaschetta ha 160 strati e circa 3 h di tempo stimato, il coperchio 15 strati e circa 1 h. Il tempo è una stima. Una temperatura o velocità oltre il limite del profilo viene rifiutata, mai abbassata; `check-profile` dice quali limiti non ha potuto controllare perché il costruttore non li dichiara.

## Prima di stampare

Apri il codice G in un visualizzatore e guarda i primi strati, controlla le righe iniziali per la tua stampante (`G28`, temperature) e resta vicino alla stampante alla prima prova. I pezzi non sono stati stampati: verifica l'accoppiamento della scheda e del coperchio su una prima stampa.
