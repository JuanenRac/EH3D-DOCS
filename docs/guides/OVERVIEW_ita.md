# Panoramica: quale programma fa cosa e come si collegano

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*Traduzione non rivista da un madrelingua.*

EH3D è un insieme di programmi separati per una piccola officina. Ognuno è utile da solo; si scambiano **file**, e i programmi che comandano macchine possono anche inviare il lavoro a un unico **server**. Ogni repository è su `https://github.com/JuanenRac/<name>`; l'elenco completo con le release è nella [mappa della suite](../SUITE_MAP.md). Nulla di tutto ciò ha eseguito un lavoro su una macchina: vedete [la prima pagina delle guide](README_ita.md).

## In base a cosa volete fare

| Volete | Programma | Comando o finestra |
|---|---|---|
| disegnare uno schema e una scheda | EH3D-PHOENIX-PCB | `phoenix` |
| disegnare un contenitore o un pezzo meccanico | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| guardare file Gerber e di foratura | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| fresare il rame di una scheda (isolamento) | EH3D-ISOCAM | `eh3d-isocam` |
| forare una scheda su una Bungard CCD | EH3D-DRILLPRO, o EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| contornare una scheda su una Bungard CCD | EH3D-ROUTEPRO, o EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| tagliare uno stencil per pasta saldante | EH3D-STENCILCAM | `eh3d-stencilcam` |
| pianificare il posizionamento dei componenti | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| stampare in 3D | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| incidere o tagliare con un laser | EH3D-PHOENIX-LASER | `phoenix-laser` |
| eseguire un programma G-code su una CNC | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| correggere Z per un piano non piatto | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| controllare un programma G-code prima di eseguirlo | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| trovare i riferimenti fiduciali in un'immagine | EH3D-VISION-STUDIO | `eh3d-vision` |
| tenere un elenco degli utensili e della loro usura | EH3D-TOOL-MANAGER | `eh3d-tools` |
| avviare i programmi da un solo posto | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

I repository intorno allo strumento di progettazione (il verificatore, la simulazione termica, i profili di produzione, la cronologia del progetto, il passaporto di progetto, la banca dati dei componenti, il ponte di laboratorio, l'esploratore di progetti e il laboratorio di validazione) sono librerie ai primi passi con riga di comando, provate solo su dati creati dai loro stessi test. EH3D-HYDRA-BRIDGE è pianificato: ha una proposta di contratto con le sue identità e ancora nessun adattatore.

Gli strumenti di pianificazione `drillpro-plan` e `routepro-plan` si compilano dai sorgenti; i pacchetti delle release contengono i programmi con le loro schermate.

## Come si collegano i pezzi

```text
 design                  CAM and checks                       machine
 ------                  --------------                       -------
 PHOENIX-PCB --Gerber--> ISOCAM, STENCILCAM, GERBERVIEWER
             --drill---> ISOCAM drills -> DRILLPRO ---------.
             --outline-> ISOCAM route  -> ROUTEPRO ---------+--> Bungard CCD (RS-232, USB, or NODE-BUNGARD)
             --positions-> PHOENIX-PNP                       |
 PHOENIX-CAD --STL-----> PHOENIX-3DP --G-code--> printer     |
             --DXF, SVG-> PHOENIX-LASER, PHOENIX-CNC         |
                                                             |
 DRILLPRO, ROUTEPRO, PHOENIX-CNC, PHOENIX-LASER, ... ---> EH3D-SERVER ---> nodes, GRBL controller, simulator
                                                             ^
                  STUDIO (web), ANDROID and IOS apps, touch screens
```

Le frecce mostrano quale file o messaggio un programma produce per un altro. Non sono una catena provata: nessun progetto l'ha percorsa tutta, e la lettura di un file fatto da un altro programma della suite va controllata ogni volta (apritelo, contate i fori, guardate il contorno).

## I tre modi in cui i programmi si scambiano il lavoro

1. **File semplici**: Gerber, Excellon, HP-GL, DXF, SVG, STL, G-code, CSV.
2. **Il progetto `.eh3d`**: un solo file con un ramo per ogni programma; un programma scrive solo il proprio ramo e segnala quando ciò che ha fatto è superato ([PROJECT_FILE.md](../PROJECT_FILE.md)).
3. **Il server**: i programmi inviano lavori o conservano risultati su EH3D-SERVER, che altri client poi leggono ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_ita.md)). Ogni programma funziona anche senza.

## Chi può raggiungere una macchina

Una macchina è raggiunta direttamente da un programma (porta seriale o nodo, indicato nel suo file macchina) oppure dal server. Il pannello web, le app del telefono e gli schermi tattili parlano solo con il server. Senza alcuna configurazione, DRILLPRO, ROUTEPRO e BUNGARD-GUI girano su un **simulatore** e non muovono nulla.
