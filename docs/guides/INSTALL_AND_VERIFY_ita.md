# Installare una release e verificare il download

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*Traduzione non rivista da un madrelingua.*

## Che cosa contiene una release

| File | Che cos'è |
|---|---|
| il pacchetto | un programma (`.zip` per Windows, `.tar.gz` per Linux e macOS), un'immagine firmware (`.bin`), l'app Android (`.apk`), le pagine di Studio o un archivio dei sorgenti |
| `<package>.sha256` | lo SHA-256 di quel pacchetto: mostra che il file è arrivato intero |
| `<package>.sig` | una firma OpenSSH di quel pacchetto: mostra chi l'ha fatto (l'app Android non ne ha una propria, la firma il registro) |
| `eh3d-release.json` | il registro: il repository, la versione e ogni file con architettura, dimensione e SHA-256 |
| `eh3d-release.json.sig` | la firma del registro |
| `SHA256SUMS` | in molte release, non in tutte: lo SHA-256 degli altri file della release in un unico elenco |

Ogni pacchetto ha il proprio `.sha256`, e il registro li elenca tutti. `SHA256SUMS` non è firmato: come un `.sha256`, mostra solo che un file è arrivato intero, quindi non sostituisce la verifica delle firme qui sotto. Le release pubblicate prima che esistesse il registro hanno solo il `.sha256` e il `.sig` di ogni file.

## Quale pacchetto

| Avete | Prendete il file che finisce con |
|---|---|
| Windows a 64 bit (32 bit) | `windows-x86_64.zip` (`windows-x86.zip`) |
| Linux su un PC | `linux-x86_64.tar.gz` |
| Linux su un CM5 o altro ARM a 64 bit | `linux-aarch64.tar.gz` (pubblicato per il server) |
| macOS su Apple silicon (Intel) | `macos-arm64.tar.gz` (`macos-x86_64.tar.gz`) |
| un nodo o uno schermo tattile | `-complete.bin` per la prima scrittura via cavo, `-app.bin` per un aggiornamento dal pannello del nodo; il nome dice anche quale scheda (`s3-eth`, `s3-wifi`, `p4`) |

Non tutti i repository pubblicano tutti i sistemi. DRILLPRO e ROUTEPRO pubblicano anche pacchetti `console` che girano in un terminale.

## Verificatelo

1. Mettete il pacchetto e gli altri quattro file in una cartella.
2. Salvate la chiave pubblica delle release in un file chiamato `allowed_signers`. La riga da salvare, e la sua impronta, sono in [RELEASE_KEY.md](../RELEASE_KEY.md). Prendetela da questo repository, non dalla cartella scaricata.
3. Il modo facile, con Python e `ssh-keygen`, da una copia di questo repository:

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS` (codice di uscita 0) significa che ogni file della cartella è garantito: corrisponde al suo `.sha256`, il suo `.sig` è una firma valida della chiave e concorda con il registro firmato. Un file che nulla garantisce (aggiunto alla cartella, oppure una cartella al suo interno) viene nominato e fa fallire la verifica. Un file che il registro nomina e che non è nella cartella dà solo un avviso (`WARNING`) con `--dir`, e fa fallire con `--repo` e `--all`. Il codice di uscita 1 significa che qualcosa non va e ogni riga dice cosa; 2 è un uso errato.

4. A mano, su Linux o macOS:

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

Su Windows PowerShell, che non ha la redirezione `<`:

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

La risposta deve essere `Good "eh3d-release" signature`. Poi aprite `eh3d-release.json` e controllate che indichi il repository e la versione voluti, e il vostro file con il suo SHA-256. Se qualcosa non corrisponde, non eseguite il file.

La firma la controllate voi, non il sistema operativo: non è un certificato di firma del codice di Windows o macOS.

## Installate

Un programma desktop non richiede un installatore: decomprimete l'archivio in una cartella vostra ed eseguite il programma al suo interno. Tenete insieme i file della cartella (alcuni pacchetti portano accanto al programma una libreria per i file PDF, esempi di configurazione o guide).

* **Server e pannello web**: [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_ita.md) e `docs/DEPLOY.md` di EH3D-SERVER.
* **App Android**: verificate la cartella come sopra, poi installate il `.apk` consentendo l'installazione da quella origine. Un aggiornamento si installa sopra la vecchia app solo se entrambe sono firmate con la stessa chiave Android.
* **App per iPhone**: non c'è un pacchetto da installare; va compilata su un Mac con Xcode, e non è mai stata compilata né eseguita come app intera.
* **Firmware dei nodi**: [NODES_AND_SAFETY.md](NODES_AND_SAFETY_ita.md). Nessuna immagine è stata eseguita su una scheda.

## Aggiornamenti

Come si aggiornano il CM5, un PC di sviluppo e l'interfaccia moderna è in [UPDATING.md](../UPDATING.md), e il lavoro da una cartella di release senza GitHub in [LOCAL_WORK.md](../LOCAL_WORK.md). Nessuno di questi ha ancora aggiornato un'installazione reale.
