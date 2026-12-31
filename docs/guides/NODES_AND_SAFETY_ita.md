# Nodi, schermi tattili e sicurezza

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

*Traduzione non rivista da un madrelingua.*

## La regola

**Nessun programma, nodo o schermo della suite è un dispositivo di sicurezza.** L'arresto di emergenza, i finecorsa, le protezioni, l'involucro e gli interblocchi appartengono alla macchina e sono cablati in modo da funzionare con tutti i computer e le schede spenti. Il software cerca, in caso di guasto, di fermarsi e rifiutare, ma **nulla di questo è stato dimostrato su hardware reale**: nessun firmware della suite è stato scritto o eseguito su una scheda.

## Le schede

| Scheda | A che serve | Stato |
|---|---|---|
| EH3D-NODE-BUNGARD (ESP32-S3) | porta in rete la porta RS-232 dell'unità di controllo di una Bungard CCD, ne legge le spie, comanda un mandrino | il firmware si compila; mai eseguito su una scheda; la scheda di supporto è un disegno sulla carta |
| EH3D-NODE-BUNGARD-AUX (ESP32-S3) | sulla testa di foratura: altezza del piano tramite laser, velocità e temperatura del mandrino, telecamera, anello LED, un'uscita di protezione | il firmware si compila; mai eseguito; nessun sensore è stato letto |
| EH3D-NODE-BUNGARD-HMI, EH3D-NODE-HMI-GUI (schermi ESP32-P4) | pannello tattile accanto a una macchina | immagini compilate; mai eseguite su un modulo; ancora nessun collegamento diretto a una macchina |
| EH3D-NODE-PNP-HEAD, EH3D-NODE-PNP-FEEDER | testa e alimentatori a nastro di una macchina di posizionamento | regole e un simulatore; immagini sperimentali pubblicate, **mai eseguite su una scheda** |

## Che cosa fa il nodo della macchina quando qualcosa va storto (provato solo su computer)

* Senza il token giusto non accetta nulla che muova; senza token impostato rifiuta il controllo.
* I byte sono accettati solo mentre il collegamento è armato.
* Un collegamento muto per 3 secondi (`idle_ms`) o caduto: la coda viene svuotata, i driver dei motori si spengono e la velocità del mandrino va a 0. Un interruttore, spento per impostazione predefinita, gli permette invece di finire il lavoro in coda.
* Il suo pannello ha un pulsante di arresto per gli amministratori.
* Ha un **ingresso fisico di arresto di emergenza, disattivato di fabbrica** (`machine.estop`): finché è disattivato, il nodo non legge un pulsante collegato a esso. Lo attivi con `estop.enabled` (il pannello richiede di nuovo la password), colleghi il pulsante come anello normalmente chiuso verso massa attraverso un ingresso protetto (`docs/WIRING.md`) e lo provi, premendo e staccando un filo (`docs/HARDWARE_CHECKLIST.md`). Ferma il mandrino e il movimento tramite il firmware, quindi non sostituisce il circuito di arresto della macchina. Il nodo vede i finecorsa solo attraverso le spie.
* Il collegamento non è cifrato. Tenete i nodi su una rete propria.

Il nodo della testa di foratura apre la sua uscita di protezione quando il mandrino è troppo veloce o troppo caldo, e considera caldo un sensore di temperatura muto. Quell'uscita è un segnale per la linea di arresto dell'unità di controllo, non un suo sostituto: cablatela in modo che un nodo morto fermi il mandrino.

Un nodo di posizionamento passa in uno stato sicuro quando smette di sentire il server e aspetta una persona.

## Prima configurazione di un nodo (non ancora provata su una scheda)

1. Scaricate il `-complete.bin` della **vostra scheda** e verificatelo ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_ita.md)).
2. Scrivetelo via cavo: `python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`.
3. Collegatevi al Wi-Fi `EH3D-SETUP-xxxxxx` che il nodo apre. La sua password è il codice di configurazione mostrato sulla console USB del nodo.
4. Aprite `http://192.168.4.1/`, create l'amministratore, poi impostate la rete e, in **Machine**, un token da 8 a 64 caratteri.

Questa è la procedura di EH3D-NODE-BUNGARD (`docs/NODE_FIRMWARE.md`). Gli altri nodi hanno il proprio `README.md` e `docs/`. Ogni repository di nodo ha anche `docs/USER_MANUAL.md` e `docs/WIRING_AND_FLASHING.md`, in otto lingue; il cablaggio di questo nodo è anche in `docs/WIRING.md`.

## Prima del primo lavoro su una macchina vera

1. Leggete `docs/HARDWARE_CHECKLIST.md` di ogni scheda che usate, e di EH3D-DRILLPRO per la connessione seriale. Una prova di arresto fallita significa: non eseguite alcun lavoro.
2. Provate l'arresto di emergenza della macchina con tutto collegato, e di nuovo con il computer spento.
3. Impostate i limiti di corsa, velocità e mandrino della vostra macchina, prudenti all'inizio.
4. Muovete ogni asse a piccoli passi senza punta nel mandrino. Controllate direzione e distanza con un righello.
5. Eseguite un lavoro in aria, sopra il pezzo, prima di tagliare.
6. Restate accanto alla macchina, con l'arresto a portata di mano, finché non ha finito.

## Interruttori prudenti di proposito

Gli interruttori di sicurezza del server e i blocchi degli schermi (conferma a schermo, arresto hardware mantenuto, comandi vocali spenti) partono nella posizione restrittiva. Un valore errato o sconosciuto in un file di impostazioni viene rifiutato o torna al valore sicuro predefinito. Allentarne uno è una vostra decisione: leggete prima che cosa fa.
