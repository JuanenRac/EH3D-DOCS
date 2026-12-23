# Visão geral: que programa faz o quê e como se ligam

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*Tradução sem revisão de um falante nativo.*

A EH3D é um conjunto de programas separados para uma pequena oficina. Cada um é útil sozinho; trocam **ficheiros**, e os programas que comandam máquinas podem também enviar o seu trabalho a um único **servidor**. Cada repositório está em `https://github.com/JuanenRac/<name>`; a lista completa com as releases está no [mapa da suite](../SUITE_MAP.md). Nada disto executou um trabalho numa máquina: veja [a primeira página dos guias](README_por.md).

## Pelo que quer fazer

| Quer | Programa | Comando ou janela |
|---|---|---|
| desenhar um esquema e uma placa | EH3D-PHOENIX-PCB | `phoenix` |
| desenhar uma caixa ou uma peça mecânica | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| ver ficheiros Gerber e de furação | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| fresar o cobre de uma placa (isolamento) | EH3D-ISOCAM | `eh3d-isocam` |
| furar uma placa numa Bungard CCD | EH3D-DRILLPRO, ou EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| fresar o contorno de uma placa numa Bungard CCD | EH3D-ROUTEPRO, ou EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| cortar um stencil de pasta de solda | EH3D-STENCILCAM | `eh3d-stencilcam` |
| planear a colocação de componentes | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| imprimir em 3D | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| gravar ou cortar com laser | EH3D-PHOENIX-LASER | `phoenix-laser` |
| executar um programa de código G numa CNC | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| corrigir Z numa mesa que não é plana | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| verificar um programa de código G antes de o executar | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| encontrar marcas fiduciais numa imagem | EH3D-VISION-STUDIO | `eh3d-vision` |
| manter uma lista de ferramentas e do seu desgaste | EH3D-TOOL-MANAGER | `eh3d-tools` |
| arrancar os programas a partir de um só sítio | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

Os repositórios à volta da ferramenta de desenho (o verificador, a simulação térmica, os perfis de fabrico, o histórico de desenho, o passaporte de projeto, a base de dados de componentes, a ponte de laboratório, o explorador de desenhos e o laboratório de validação) são bibliotecas iniciais com linha de comandos, testadas apenas com dados criados pelos seus próprios testes. O EH3D-HYDRA-BRIDGE está planeado: tem uma proposta de contrato com as suas identidades e ainda nenhum adaptador.

As ferramentas de planeamento `drillpro-plan` e `routepro-plan` compilam-se a partir do código fonte; os pacotes das releases trazem os programas com os seus ecrãs.

## Como as peças se ligam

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

As setas mostram que ficheiro ou mensagem um programa produz para outro. Não são uma cadeia testada: nenhum desenho a percorreu toda, e a leitura de um ficheiro feito por outro programa da suite deve ser sempre verificada (abra-o, conte os furos, veja o contorno).

## As três formas de os programas partilharem trabalho

1. **Ficheiros simples**: Gerber, Excellon, HP-GL, DXF, SVG, STL, código G, CSV.
2. **O projeto `.eh3d`**: um só ficheiro com um ramo para cada programa; cada programa escreve apenas o seu ramo e avisa quando o que fez está desatualizado ([PROJECT_FILE.md](../PROJECT_FILE.md)).
3. **O servidor**: os programas enviam trabalhos ou guardam resultados no EH3D-SERVER, que outros clientes depois leem ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_por.md)). Todos os programas funcionam sem ele.

## Quem pode chegar a uma máquina

A uma máquina chega um programa diretamente (porta série ou nó, definido no seu ficheiro de máquina) ou o servidor. O painel web, as aplicações de telemóvel e os ecrãs táteis só falam com o servidor. Sem qualquer configuração, o DRILLPRO, o ROUTEPRO e o BUNGARD-GUI funcionam num **simulador** e não movem nada.
