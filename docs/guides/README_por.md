# Guias do utilizador

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*Tradução sem revisão de um falante nativo.*

Guias para quem quer usar a suite. As páginas de referência um nível acima ([SUITE_MAP.md](../SUITE_MAP.md), [CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md), [ARCHITECTURE.md](../ARCHITECTURE.md)) descrevem o que existe; estas dizem como o usar. Cada guia existe também em inglês, espanhol, alemão, francês, italiano, japonês e chinês (ligações no topo de cada página); as traduções não foram revistas por um falante nativo.

| Guia | Leia-o para |
|---|---|
| [OVERVIEW.md](OVERVIEW_por.md) | saber o que faz cada programa e como se ligam |
| [GETTING_STARTED.md](GETTING_STARTED_por.md) | experimentar a suite num computador, sem nenhuma máquina |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_por.md) | descarregar uma release e verificar quem a fez |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_por.md) | passar de uma placa aos ficheiros Gerber, de furação, isolamento, fresagem do contorno, stencil e colocação |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_por.md) | trabalhar com uma impressora 3D, um laser ou uma CNC |
| [FABRICATION_por.md](FABRICATION_por.md) | enviar um projeto para a fábrica, saber quem o pode ler e receber os resultados |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_por.md) | pôr o servidor a funcionar e entrar pela web, pelos programas e pelos telemóveis |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_por.md) | saber o que fazem as placas e do que nenhum software da suite o protege |
| [SETTINGS_FILES.md](SETTINGS_FILES_por.md) | encontrar o ficheiro que guarda uma definição |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_por.md) | perceber um código de saída ou uma recusa |

Os trabalhos passo a passo com todos os comandos estão nos [tutoriais](../tutorials/README_por.md), entre eles [o servidor num Raspberry Pi CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_por.md).

As palavras da suite estão no [glossário](../GLOSSARY.md) (em inglês).

## Leia isto antes de alguma coisa se mexer

**A suite foi testada em computadores, não em máquinas.** A única exceção é o protocolo série do EH3D-DRILLPRO, que moveu os eixos de uma Bungard CCD MTC (a procura de referência e os movimentos de cada eixo). Nenhum trabalho completo foi executado numa máquina. Nenhum firmware de nó ou de ecrã tátil foi executado numa placa. Nenhum laser queimou, nenhuma impressora imprimiu e nenhuma placa foi fresada com um ficheiro da suite. Uma pessoa viu no ecrã, a funcionar bem, as janelas do EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (não a sua alteração de segurança mais recente), EH3D-SUITE-LAUNCHER, EH3D-STUDIO e os programas PHOENIX (PCB, PNP, CAD, CNC, LASER e 3DP); as dos restantes programas não foram vistas num ecrã. Ver uma janela nada diz sobre o hardware: não se usou nenhuma máquina, câmara ou impressora. Quando um guia diz que uma coisa funciona, significa que os testes do seu repositório passam.

Um programa da suite nunca é um sistema de segurança. Mantenha a paragem de emergência, os fins de curso e as proteções da máquina e do seu controlador, e fique junto da máquina.
