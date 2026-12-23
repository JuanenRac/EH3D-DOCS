# Codici di uscita e risoluzione dei problemi

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

*Traduzione non rivista da un madrelingua.*

## Codici di uscita degli strumenti a riga di comando

| Codice | Significato |
|---|---|
| `0` | fatto |
| `1` | non fatto: un controllo ha trovato qualcosa o non ha potuto decidere, o un file non si è potuto leggere o scrivere |
| `2` | uso errato: un'opzione o un comando sconosciuto, o manca qualcosa |
| `3` | fatto con avvisi (per esempio `eh3d-camdebug`, o un'importazione di `phoenix` che ha lasciato fuori qualcosa) |
| `10` | c'è qualcosa da fare (l'aggiornatore: è disponibile un aggiornamento) |

Non tutti i programmi seguono ancora la tabella; [CONVENTIONS.md](../CONVENTIONS.md) elenca le differenze. **Leggete le ultime righe dell'output**, che dicono cosa è fallito. In uno script, trattate ogni codice diverso da 0 (e da 3, se gli avvisi vi stanno bene) come un arresto.

## Programmi

| Che cosa vedete | Causa e che cosa fare |
|---|---|
| Una compilazione fallisce perché manca una cartella `EH3D-...` | Clonate quel repository accanto a questo ([GETTING_STARTED.md](GETTING_STARTED_ita.md)) |
| Un file di foratura viene rifiutato: nessun formato numerico | Il file non dice come sono scritti i suoi numeri. Controllate nel programma che l'ha fatto e indicate `--drill-format` (`mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz`); una scelta sbagliata sposta i fori |
| Un errore indica una riga di un file di impostazioni | Una chiave sconosciuta, ripetuta o fuori intervallo: correggete quella riga |
| `check` o `simulate` termina con 1 ma non elenca problemi | Il risultato non è conclusivo: non si è potuta esaminare parte del file |
| Il file di uscita esiste già | Diversi programmi non scrivono mai sopra un file: scegliete un altro nome o date l'opzione `--force` o `--overwrite` se il programma l'ha |
| Il lavoro gira ma nessuna macchina si muove | Non c'è un file macchina, o `connection = demo`: è il simulatore |
| Quadratini vuoti al posto del testo cinese o giapponese | Installate un font CJK |
| Nessuna finestra su Linux | Una finestra richiede X11 o Wayland; via SSH usate la versione `console` di DRILLPRO o ROUTEPRO |
| Un progetto dice di essere superato | Il lavoro è cambiato dopo che il risultato è stato fatto: rifate il risultato |

## Server

Gli errori dell'API sono `{"error": "code", "detail": "..."}`.

| Che cosa vedete | Causa e che cosa fare |
|---|---|
| Altri computer non riescono a collegarsi | Per impostazione predefinita ascolta solo su questo computer: vedete `listen` e `network_open` |
| Esce con 1 all'avvio | La porta è occupata o la cartella dati non si può aprire |
| Esce con 2 | Un'impostazione o un file non ha superato il controllo: eseguite `eh3d-server --check` |
| `403 https_required` | Il client non è su una rete privata: usate il proxy HTTPS |
| `429 throttled` | Troppe password sbagliate: aspettate |
| `403 forbidden` / `forbidden_scope` | Il ruolo è troppo basso / al token manca l'ambito |
| Un telefono o un nuovo browser non può avviare un lavoro | Non è una postazione registrata ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_ita.md)) |
| `409 machine_busy` | Un solo lavoro alla volta su una macchina |
| `422 wrong_machine` | Quel tipo di lavoro non può andare a quel tipo di connessione |
| `409 question_changed` | Il lavoro ora chiede altro: rileggete e rispondete a quello |
| `422 paths_changed` | Le impostazioni della macchina sono cambiate da quando il lavoro è stato creato: guardate i nuovi percorsi e riavviate |
| `422 no_work` | Tutti gli utensili o i fori sono stati esclusi |
| Un lavoro G-code su una macchina `grbl` fallisce subito | Il server è stato compilato senza `--features serial` |
| Lo `status` di `/api/v1/health` è `degraded` | Il disco non accetta file, o un thread è fallito: leggete il log e riavviate |

Ogni codice del server è elencato in `docs/error-codes.json` di EH3D-SERVER, e le famiglie di codici della suite in [ERROR_CODES.md](../ERROR_CODES.md).

## Nodi

| Che cosa vedete | Causa e che cosa fare |
|---|---|
| Il nodo rifiuta il controllo | Nessun token impostato, o uno sbagliato |
| Il pannello risponde `409 machine_armed` | Un programma tiene la macchina: non salva le impostazioni finché non la lascia |
| Avete perso la password | Tenete premuto BOOT per otto secondi entro i primi trenta dall'accensione: impostazioni e utenti vengono cancellati (EH3D-NODE-BUNGARD) |
| Il nodo riapre `EH3D-SETUP-...` | Per un po' non ha ottenuto un indirizzo: impostate di nuovo la rete |

Queste informazioni vengono dalla documentazione del firmware, che non è stato eseguito su una scheda.

## Un download che non supera la verifica

Non eseguitelo. Scaricatelo di nuovo dalla pagina delle release del repository e controllate la chiave usata ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_ita.md)).

## Segnalare un problema

Aprite una issue nel repository del programma con la versione, il comando, l'output e un piccolo file inventato che lo mostri. Non incollate schede reali, token o password. Segnalate una vulnerabilità in privato (`SECURITY.md` del repository).
