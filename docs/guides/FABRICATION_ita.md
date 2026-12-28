# Fabbricazione: dal progetto alla fabbrica e ritorno

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

Un progetto `.eh3d` può portare ciò che serve a un'altra persona per costruire il prodotto, e riportare ciò che è stato costruito. Questa guida dice cosa vi entra, chi può vederlo e cosa esce. Il lavoro con tutti i comandi è nel [tutorial](../tutorials/TUTORIAL_FABRICATION_ita.md), con un esempio inventato.

**Provato solo al computer.** Nessuna fabbrica, assemblatore, programmatore di chip o strumento ha partecipato, e nessun lotto reale è tornato. Il formato è la versione 1.1 di [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC). I programmi descritti qui possono essere più nuovi della loro ultima release: guarda il CHANGELOG di ciascuno.

## I rami

| Ramo | Cosa contiene |
|---|---|
| `code` | i sorgenti di ogni progetto software, il comando di compilazione come testo, l'inventario delle licenze |
| `firmware` | le immagini compilate con dimensione, SHA-256 e indirizzo, i passi di programmazione, l'inventario delle licenze |
| `assembly` | parti, passi di montaggio con immagini, coppie di serraggio |
| `test` | il piano di prova: passi, strumenti, limiti, il firmware usato per provare |
| `production` | lotti e unità: numeri di serie, cosa è stato programmato e misurato, non conformità |
| `product` | varianti, etichette, imballaggio, manuali, dichiarazioni, ricambi, indirizzo di assistenza |

Gli altri rami del progetto (scheda, dati di fabbricazione, piazzamento, CAD, programmi macchina) non si ripetono qui. Nulla di un ramo viene compilato, eseguito o programmato perché un programma apre il file. Un limite del piano di prova è un'informazione: non autorizza una tensione né un movimento.

## Dove si fa

| Attività | EH3D-STUDIO con EH3D-SERVER | EH3D-SUITE-LAUNCHER (senza server) | `eh3d-project` di EH3D-COMMON |
|---|---|---|---|
| Scrivere i rami | moduli per `code`, `firmware`, `assembly`, `test`, `product` | li elenca soltanto | da una cartella per ramo |
| Creare un pacchetto firmato | sì; la firma si fa con `eh3d-project sign-request` | sì | sì |
| Cifrare i rami con una password | quando si crea il pacchetto | no | `encrypt-branch` |
| Importare i risultati di un lotto | sì, con la chiave pubblica della fabbrica | sì | sì |
| Accettare risultati senza firma verificata | non offerto | solo con un'opzione spenta di serie | solo con `--accept-unsigned` |

In Studio è la scheda **Fabbricazione** della pagina **Progettazione e produzione**. Richiede l'interruttore `fabrication_enabled` del server, spento finché un amministratore non lo accende; fino ad allora il server risponde `409 fabrication_off`. Le app per telefono e gli schermi tattili non hanno una sezione Fabbricazione.

## Chi vede cosa sul server

| Azione | Ruolo minimo |
|---|---|
| Vedere i rami, scaricare un loro file, vedere cosa conterrebbe un pacchetto | osservatore |
| Creare un file, scrivere un ramo, creare e firmare un pacchetto, esaminare e importare risultati | operatore |
| Il profilo `developer`, o un pacchetto con sorgenti spuntati | amministratore |
| Leggere i sorgenti, o scaricare l'intero file di un progetto che li contiene | amministratore |

Un token richiede inoltre gli ambiti `projects:read` o `projects:write`, e la persona deve avere accesso al progetto. Il launcher e la riga di comando non hanno ruoli: chi può leggere il file può leggere tutto ciò che non è cifrato.

## Sorgenti, segreti e licenze

* **Sorgenti** sono `code`, il disegno in `cad` e gli originali importati sotto `origin/`. Escono solo con il profilo `developer`, o quando una persona li spunta a mano per quell'esportazione.
* **I segreti** vengono rifiutati quando si scrive un ramo e quando si crea un pacchetto: chiavi private, password e token salvati. Un controllo di nomi e testo non trova ogni segreto; guarda l'elenco dei file prima di inviarlo.
* **Licenze:** `firmware` non può uscire senza il suo inventario. Un componente copyleft o di licenza sconosciuta è nominato in un avviso. Il programma non decide se devi offrire i sorgenti.
* **Cifratura:** nomi, dimensioni ed elenco dei rami restano leggibili. Invia la password per una via diversa dal file. Il server non cifra `common`, `firmware` né `production`.
* **I dati personali** non sono ammessi in `production`: operatori e postazioni sono codici. Una nota è testo libero, quindi leggi quelle che ricevi.

## Il pacchetto per la fabbrica

| Profilo | Rami che prende |
|---|---|
| `pcb-fab` | `manufacturing`, e `pcb` se lo aggiungi |
| `assembly` | `manufacturing`, `pnp`, `assembly`, e `pcb` se lo aggiungi |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` |
| `developer` | tutti i rami, sorgenti compresi |
| `return` | solo `production` (ciò che la fabbrica rimanda) |

Un profilo prende solo i rami che il progetto ha. Il pacchetto è un file nuovo; il progetto non cambia. Viene mostrato prima di scriverlo ed è firmato con la chiave Ed25519 del proprietario, sul suo computer. La chiave segreta non viene mai inviata al server e il browser non la chiede mai. Consegna alla fabbrica la chiave pubblica (il file `.pub`) per una via diversa dal pacchetto.

## Lotti e risultati

La fabbrica restituisce un file per lotto, firmato con la propria chiave. Il proprietario lo importa: un lotto di un altro progetto è rifiutato, un ritorno senza una firma che verifichi con la chiave indicata è rifiutato, e un lotto già presente con altro contenuto si sostituisce solo se lo chiedi. L'importazione toglie la firma del progetto: firmalo di nuovo.

## Cosa non fa

Non programma chip, non comanda strumenti di prova e non controlla che la fabbrica abbia fatto ciò che dice il piano. I risultati di programmazione sono ciò che la fabbrica ha scritto. Programmare via cavo non controlla la firma di un'immagine, a meno che lo faccia il chip stesso. Una firma dice chi ha creato il file, non che il prodotto sia sicuro o conforme a una norma. Un esempio con firmware reale è il [pilota di fabbricazione di EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_ita.md); la prova su scheda è ancora da fare.
