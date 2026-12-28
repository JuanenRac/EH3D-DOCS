# Guide per l'utente

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*Traduzione non rivista da un madrelingua.*

Guide per chi vuole usare la suite. Le pagine di riferimento un livello più su ([SUITE_MAP.md](../SUITE_MAP.md), [CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md), [ARCHITECTURE.md](../ARCHITECTURE.md)) descrivono ciò che esiste; queste dicono come usarlo. Ogni guida è disponibile anche in inglese, spagnolo, tedesco, francese, giapponese, cinese e portoghese europeo (collegamenti in cima a ogni pagina); le traduzioni non sono state riviste da un madrelingua.

| Guida | Da leggere per |
|---|---|
| [OVERVIEW.md](OVERVIEW_ita.md) | sapere che cosa fa ogni programma e come si collegano |
| [GETTING_STARTED.md](GETTING_STARTED_ita.md) | provare la suite su un computer, senza macchine |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_ita.md) | scaricare una release e controllare chi l'ha fatta |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_ita.md) | passare da una scheda ai file Gerber, di foratura, isolamento, contornatura, stencil e posizionamento |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_ita.md) | lavorare con una stampante 3D, un laser o una CNC |
| [FABRICATION_ita.md](FABRICATION_ita.md) | mandare un progetto in fabbrica, sapere chi può leggerlo e ricevere i risultati |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_ita.md) | far funzionare il server e accedere dal web, dai programmi e dai telefoni |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_ita.md) | sapere cosa fanno le schede e da cosa nessun software della suite protegge |
| [SETTINGS_FILES.md](SETTINGS_FILES_ita.md) | trovare il file che contiene un'impostazione |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_ita.md) | capire un codice di uscita o un rifiuto |

I lavori passo per passo con tutti i comandi sono nei [tutorial](../tutorials/README_ita.md), tra cui [il server su un Raspberry Pi CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_ita.md).

Le parole della suite sono nel [glossario](../GLOSSARY.md) (in inglese).

## Da leggere prima che qualcosa si muova

**La suite è stata provata su computer, non su macchine.** L'unica eccezione è il protocollo seriale di EH3D-DRILLPRO, che ha mosso gli assi di una Bungard CCD MTC (la ricerca del riferimento e i movimenti di ogni asse). Nessun lavoro completo è stato eseguito su una macchina. Nessun firmware di nodo o di schermo tattile è stato eseguito su una scheda. Nessun laser ha inciso, nessuna stampante ha stampato e nessuna scheda è stata fresata con un file della suite. Una persona ha visto a schermo, funzionanti bene, le finestre di EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (non la sua modifica di sicurezza più recente), EH3D-SUITE-LAUNCHER, EH3D-STUDIO e i programmi PHOENIX (PCB, PNP, CAD, CNC, LASER e 3DP); quelle degli altri programmi non sono state guardate su uno schermo. Vedere una finestra non dice nulla sull'hardware: non è stata usata nessuna macchina, telecamera o stampante. Quando una guida dice che una cosa funziona, significa che i test del suo repository passano.

Un programma della suite non è mai un sistema di sicurezza. Mantenete l'arresto di emergenza, i finecorsa e le protezioni della macchina e del suo controllore, e restate accanto alla macchina.
