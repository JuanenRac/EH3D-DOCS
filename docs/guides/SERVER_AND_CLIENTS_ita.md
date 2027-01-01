# Il server e i suoi client

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*Traduzione non rivista da un madrelingua.*

EH3D-SERVER conserva utenti, macchine e lavori, esegue i lavori sulle macchine e dice a ogni client come procedono. È facoltativo. **È stato provato contro un simulatore; nessuna macchina è stata comandata tramite esso, e non è stato installato su un vero CM5 come descrivono queste pagine.** I documenti di riferimento sono in quel repository: `docs/DEPLOY.md` (installazione), `docs/API.md` (comportamento), `docs/openapi.yaml` (rotte) e `docs/AUTH.md` (accessi).

## 1. Avviatelo

Prendete il pacchetto per il vostro sistema ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_ita.md)) oppure compilatelo accanto a EH3D-DRILLPRO ed EH3D-ROUTEPRO con `cargo build --release`. Copiate `server.cfg.example` in `server.cfg` e avviate `eh3d-server`. Per impostazione predefinita ascolta su `127.0.0.1:18200`: **solo questo computer può raggiungerlo**. `eh3d-server --check` verifica le impostazioni senza avviarlo.

Per installarlo come servizio su un Raspberry Pi CM5 da una release, seguite [il server su un CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_ita.md).

## 2. Create l'amministratore

Finché il server non ha utenti, stampa un codice di configurazione sulla sua console.

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

Il pannello web (sotto) fa lo stesso da un modulo. Ruoli: un **viewer** legge; un **operator** inoltre prepara, avvia e conferma lavori (fermare una macchina è consentito a ogni accesso, passo 5); un **administrator** gestisce anche utenti, token e macchine.

## 3. Aggiungete una macchina

Una macchina dice come raggiungerla, con `connection.kind`:

| Tipo | Che cos'è | Lavori |
|---|---|---|
| `demo` | un simulatore | foratura, contornatura, G-code |
| `node` | una Bungard CCD tramite EH3D-NODE-BUNGARD (indirizzo e token del nodo) | foratura, contornatura |
| `grbl` | un controllore GRBL su una porta seriale del computer del server; richiede un server compilato con `--features serial` (i pacchetti delle release lo sono) | G-code |

Iniziate con `demo`. Un lavoro viene prima tenuto **ready** (pronto); non parte mai da solo. Quando attende una risposta (un cambio utensile, una conferma prima di accendere il mandrino o il laser), qualcuno risponde.

## 4. Il pannello web (EH3D-STUDIO)

Decomprimete il pacchetto di Studio in una cartella, impostate `studio_dir` in `server.cfg` su quella cartella e riavviate. Aprite l'indirizzo del server in un browser (`http://127.0.0.1:18200/`).

## 5. Postazioni: chi può avviare una macchina

Con `auth_start_needs_station` attivo (predefinito), solo un accesso fatto da una **postazione registrata** avvia, conferma, riprende o autorizza un lavoro di una macchina che si muove; ogni altro accesso è trattato come un telefono. Un amministratore registra una postazione nella scheda Stations della pagina Security di Studio (o con `POST /api/v1/auth/stations`); la sua chiave, che inizia con `eh3dst_`, viene mostrata una sola volta. **Ogni accesso può fermare una macchina**, qualunque sia il suo ruolo o la sua postazione. Anche le app per telefono offrono l'arresto a ogni accesso: il pulsante che ferma tutte le macchine e l'arresto di una macchina o del suo lavoro. L'unica eccezione è una macchina di un plugin senza un proprio percorso di arresto, il cui lavoro può annullarlo solo un operatore; l'app rimanda allora l'osservatore all'arresto di tutte le macchine.

## 6. Programmi del computer

Create un token per ogni programma (`POST /api/v1/tokens`; mostrato una volta; dura 90 giorni salvo diversa indicazione). Un programma che avvia lavori di macchina richiede per nome l'ambito `jobs:start`.

In DRILLPRO, ROUTEPRO e BUNGARD-GUI scrivete nel file macchina:

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

Gli altri programmi (ISOCAM, STENCILCAM, AUTOLEVEL, CAM-DEBUGGER, programmi PHOENIX) hanno proprie impostazioni `server_address`, `server_token` e `server_machine`, per lo più per conservare risultati sul server o inviare lavori. I loro README elencano le impostazioni.

## 7. Telefoni e schermi tattili

* **EH3D-ANDROID-CONTROL**: scrivete l'indirizzo del server e la porta 18200 e accedete. Mostra macchine e lavori, ferma un lavoro (chiesto due volte), prepara lavori e risponde alle domande. Una versione iniziale è stata installata e provata su un telefono; nessuna versione è stata provata contro un server reale.
* **EH3D-IOS-CONTROL**: le stesse regole, trasposte; l'app non è stata compilata né eseguita.
* **EH3D-NODE-BUNGARD-HMI ed EH3D-NODE-HMI-GUI**: schermi tattili che sono client del server; il loro firmware non è stato eseguito su un modulo.

Per impostazione predefinita i telefoni non possono avviare una macchina (passo 5).

## 8. Raggiungerlo da altri computer

Impostate `listen = 0.0.0.0:18200` o attivate `network_open`, dopo aver creato l'amministratore dal computer del server stesso. Il server non fa HTTPS da sé: mettetegli davanti un proxy (`docs/DEPLOY.md` di EH3D-SERVER, sezione HTTPS) e tenetelo nella vostra rete o in una VPN. Senza HTTPS le password viaggiano in chiaro. Non apritelo a internet.

## 9. Cose facoltative, tutte disattivate per impostazione predefinita

Osservare stampanti 3D in sola lettura (`printers_enabled`), i nodi di posizionamento componenti (`pnp_nodes_enabled`), aggiornamenti da Studio (`updates_dir`), annunciare il server sulla rete (`mdns_announce`). `server.cfg.example` descrive ogni chiave, e Studio le mostra con il loro rischio. Fate il backup di `data_dir`: è tutta la memoria del server.
