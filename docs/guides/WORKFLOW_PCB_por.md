# De uma placa aos ficheiros de máquina

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*Tradução sem revisão de um falante nativo.*

Os passos abaixo encadeiam os programas da suite. Cada comando vem da documentação do próprio programa, mas **a cadeia completa nunca foi executada do princípio ao fim, nada feito assim foi fresado, furado, cortado ou montado, e nenhuma outra ferramenta abriu os ficheiros Gerber e de furação do PHOENIX-PCB.** Verifique cada ficheiro antes do passo seguinte. Substitua os nomes em maiúsculas pelos seus.

Um exemplo resolvido com uma placa pequena está no [tutorial de uma PCB aos programas Bungard](../tutorials/TUTORIAL_PCB_TO_BUNGARD_por.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. A placa

O EH3D-PHOENIX-PCB (`phoenix`) tem o seu próprio editor, lê projetos EAGLE e KiCad (leitores protótipo) e verifica uma placa. Os seus tutoriais, nos oito idiomas, estão em `docs/tutorials/` desse repositório; comece por [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). As placas de outra ferramenta de desenho podem saltar para o passo 3 com os ficheiros Gerber e Excellon que essa ferramenta escreve.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` escreve um ficheiro Gerber X2 por cada camada (`NN_<layer>.gbr`), `drill_pth.drl` e `drill_npth.drl`, `placement.csv`, `bom.csv` e `manifest.json` com o SHA-256 de cada ficheiro. Volta a ler os ficheiros antes de os escrever e nunca substitui um ficheiro que já exista. Detalhes: `docs/EXPORT.md` desse repositório.

## 2. Veja antes de cortar

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Veja a imagem: tamanho em milímetros, furos dentro do cobre, camadas umas sobre as outras, faces em espelho.

## 3. Isolamento do cobre (EH3D-ISOCAM)

**Uma só origem para todos os ficheiros.** O ISOCAM move um plot (`.plt`) para que nenhuma coordenada seja negativa e deixa o ficheiro de furação onde está, e uma placa do KiCad tem normalmente o Y negativo: o contorno seria cortado deslocado em relação aos furos. Dê os mesmos `--offset-x-mm` e `--offset-y-mm` a `isolate`, `drills` (passo 4) e `route` (passo 5), suficientemente grandes para que todas as coordenadas sejam positivas, e acrescente `--hpgl-shift-negative no` a cada plot. O [tutorial](../tutorials/TUTORIAL_PCB_TO_BUNGARD_por.md) calcula os números para a sua placa.

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

A saída é código G para `.nc`, HP-GL para `.plt` e DXF para `.dxf`. Os diâmetros das ferramentas, a profundidade, o avanço e o espelhamento da face inferior são definições: `eh3d-isocam config` mostra cada uma com o seu valor predefinido, e `--config FILE` ou uma opção com o mesmo nome altera-a. O ISOCAM não limpa o cobre entre os percursos a não ser que o peça (`rubout-area`).

## 4. Furação (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan` (tal como `routepro-plan` abaixo) não está nos pacotes das releases: execute-o a partir de uma cópia do código fonte com `cargo run --release --bin drillpro-plan -- holes.ncd`. Calcula o trabalho no papel com os mesmos furos, ferramentas e ficheiro de máquina que um arranque usa (`--data DIR` é a pasta com a tabela de ferramentas e a configuração), e indica até onde vai cada eixo. Um ficheiro de furação que não diz como os seus números estão escritos é recusado até você escolher (`--drill-format`). Compare o número de furos e o tamanho da caixa envolvente com a placa. Depois abra o ficheiro no `drillpro`; sem ficheiro de máquina, corre no simulador.

## 5. Fresagem do contorno (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

O ROUTEPRO lê HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR`; os outros comandos são contados e ignorados). A profundidade, as passagens e os avanços de cada caneta estão na sua tabela de ferramentas. O `eh3d-isocam route` já deslocou o contorno para fora do raio da fresa (`route_tool_mm`, 1 mm por predefinição), por isso, com o seu plot, não coloque `cutter_mm` no ficheiro de máquina: o ROUTEPRO deslocaria o percurso uma segunda vez e a placa sairia maior. `cutter_mm` serve apenas para um contorno desenhado na sua medida real. O EH3D-BUNGARD-GUI abre ficheiros de furação e HP-GL, e contornos Gerber e DXF, e executa os dois tipos de trabalho.

## 6. Uma mesa que não é plana

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` corrige Z com um mapa de alturas e recusa arcos a não ser que se indique `--arcs cut`. Os mapas feitos até agora vêm de uma sonda simulada (`eh3d-autolevel demo-map`); nenhuma mesa real foi medida.

## 7. Stencil de pasta de solda (EH3D-STENCILCAM)

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` indica as aberturas que não libertariam a pasta. A saída é código G para um laser ou HP-GL para uma plotter. A largura de corte (kerf) do seu laser tem de ser medida e indicada (`--kerf`). Nenhum stencil foi cortado.

## 8. Colocação dos componentes (EH3D-PHOENIX-PNP)

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

Lê ficheiros de posições do KiCad e tabelas CSV; execute primeiro `parts` e verifique que percebeu o seu, incluindo a rotação dos componentes da face inferior. A tabela de alimentadores é escrita por si (o repositório tem exemplos). Tudo corre numa máquina simulada: o programa não comanda nenhuma máquina e não tem câmara.

## O mesmo trabalho dentro de um projeto

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` e `eh3d-stencilcam project convert FILE.eh3d` trabalham sobre o trabalho que está dentro de um projeto `.eh3d`, guardam os resultados no seu próprio ramo e avisam quando o trabalho mudou desde então ([PROJECT_FILE.md](../PROJECT_FILE.md)).
