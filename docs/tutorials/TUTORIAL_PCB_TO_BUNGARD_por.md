# Tutorial: de um circuito impresso aos programas Bungard

Leve uma placa pequena (30 mm por 20 mm, duas resistências, uma via) do ficheiro de projeto aos ficheiros que o EH3D-DRILLPRO e o EH3D-ROUTEPRO carregam: furos, percursos de isolamento e contorno.

*Tradução sem revisão de um falante nativo.*

**O que foi verificado:** todos os comandos abaixo foram executados com os pacotes publicados para Windows (PHOENIX-PCB 0.3.0, GERBERVIEWER 0.1.6, ISOCAM 0.2.7, DRILLPRO 0.3.1, ROUTEPRO 0.2.8), e os três ficheiros foram carregados nos dois programas Bungard sem máquina. **Nada foi furado, fresado nem cortado.** Nenhum trabalho completo da suite correu numa máquina Bungard.

## Antes de começar

* Descarregue os pacotes e verifique-os: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_por.md) (em inglês). Execute cada programa a partir da pasta onde o descomprimiu ou indique o caminho completo. No Windows PowerShell um programa da pasta atual escreve-se `.\nome`.
* A placa de exemplo é `examples/tutorials/kicad/demo.kicad_pcb` do repositório EH3D-PHOENIX-PCB, com o ficheiro de regras `examples/tutorials/rules_relaxed.json`. Não vêm no pacote publicado: obtenha-os no repositório. Os comandos partem do princípio de que estão na pasta de trabalho.

## 1. Verificar a placa e escrever os ficheiros de fabrico

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` mostra `Confirmed: 0` e `Inconclusive: 0`. `export` escreve dez ficheiros na nova pasta `fab`, entre eles `02_f_cu.gbr` (cobre superior), `06_edge_cuts.gbr` (contorno), `drill_pth.drl` (furos metalizados) e `manifest.json`.

## 2. Ver antes de cortar

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` diz que os furos estão dentro do cobre (com uma só camada de cobre não há nada a alinhar). Não inclua o contorno no `check`: compara os centros das camadas, e um cobre que não está no meio da placa faz a verificação falhar. Abra `view.svg` num navegador e veja o tamanho, os furos e as faces em espelho.

## 3. Uma só origem para todos os ficheiros

A placa exportada tem coordenadas Y negativas (de 0 a -20). Desloque todas as saídas do ISOCAM na mesma medida, para que sejam positivas e partilhem a origem:

```text
--offset-x-mm 5 --offset-y-mm 25
```

A placa fica então de X 5 a 35 mm e de Y 5 a 25 mm. Num traçado (`.plt`) acrescente também `--hpgl-shift-negative no`. **Sem isso o ISOCAM desloca o traçado por conta própria e deixa de coincidir com o ficheiro de furação.**

## 4. Percursos de isolamento

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` responde `the tool fits between every piece of copper`. O resultado é um ficheiro HP-GL para o ROUTEPRO: 8 percursos, pena `SP1` na primeira passagem e `SP2` na segunda. A ferramenta é de 0,2 mm (`fine_tool_mm`); `eh3d-isocam config` lista todas as definições com o valor predefinido. Uma camada inferior tem de ser espelhada (definição `mirror`); este exemplo só tem a superior. Para uma máquina de código G escreva `iso.nc` e verifique-o com `eh3d-isocam simulate iso.nc`.

## 5. Furos e contorno

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` tem 3 furos: `T1` (0,3 mm, a via) e `T2` (0,8 mm, duas ilhas). `outline.plt` é um percurso já deslocado para fora pelo raio de uma fresa de 1 mm (`route_tool_mm`). Por isso não defina `cutter_mm` no ficheiro de máquina do ROUTEPRO: o percurso seria deslocado duas vezes.

## 6. Furação: EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang pt
```

Sem ficheiro de máquina o trabalho corre no simulador incluído. O ecrã principal mostra `Total 00003`, o nome do ficheiro, X de 15.01 a 24.99 e Y de 13.00 a 15.01 mm. A letra destacada de cada rótulo prime o respetivo botão. Antes de uma placa real:

* **Desfase** (dois campos, e o botão **Deslc.** para os definir movendo a cabeça): onde fica na mesa a origem dos seus ficheiros. O pacote começa com 2,50 mm.
* **Placa** (por baixo de Z): espessura da placa. O pacote começa com 1,00; escreva 1,60 para uma placa normal. **Base** é a chapa de sacrifício por baixo.
* **Ferram.**: a tabela de ferramentas. A linha `01` é o `T1` do ficheiro e a linha `02` o `T2`; os números não são diâmetros. No pacote as duas linhas têm **Curso** (quanto a ponta passa além da placa) 0.0: defina o que as suas brocas precisam e confira **Avanço** e **Fuso**.
* **Config.**: os limites são o tamanho real da sua mesa.
* **Iniciar**: o programa pergunta `Arrancar o fuso?` (**Atenção!**) e depois mostra **Troca de ferramenta** para cada ferramenta. `Esc` abre **INTERROMPIDO / E agora?** com **Cont.** e **Abortar**.

O botão **Carregar** abre outro ficheiro. `drillpro-console` desenha os mesmos ecrãs num terminal.

## 7. Isolamento e contorno: EH3D-ROUTEPRO

O ROUTEPRO tira da sua tabela a profundidade de cada pena: a pena `SP1` corta com a linha `01`. **Na tabela do pacote as linhas 01 e 02 cortam a 1,8 mm em duas passagens: com essa tabela o isolamento serraria a placa.** Faça uma pasta com a sua própria cópia de `ROUTEPRO.RTD` e `ROUTEPRO.RCF` para o isolamento:

1. Copie os dois ficheiros para uma nova pasta `iso-tools`.
2. Em `iso-tools/ROUTEPRO.RTD` mude as linhas `01` e `02` para `0.1 01 0500 0200 60000` (profundidade, passagens, avanço, avanço de descida, fuso), mantendo o número no início de cada linha. São valores de partida para um ensaio num retalho, não uma receita testada.

```bash
routepro iso.plt --data iso-tools --lang pt
routepro outline.plt --lang pt
```

O primeiro ecrã mostra `Total 00008`, o segundo `Total 00001` com X de 4.50 a 35.50 e Y de 4.50 a 25.50 mm: a placa aumentada pelo raio da fresa. Defina **Desfase** e **Placa** como no DRILLPRO, confira **Ferram.** e prima **Iniciar**. O contorno usa a linha `01` da tabela normal (1,8 mm, duas passagens).

Uma ordem sensata na máquina é furos, isolamento, contorno, sem mover a placa pelo meio.

## Antes de uma máquina real

Os programas arrancam num simulador. A máquina real escolhe-se no ficheiro `machine.cfg` (copie `machine.cfg.example`) e a partir daí **Iniciar move a máquina**. Leia o `GUIDE_por.txt` do pacote e [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_por.md). Experimente primeiro sem ferramenta no fuso e com a mão junto ao interruptor: os programas não são um sistema de segurança. O protocolo série moveu os eixos de uma Bungard CCD MTC; não correu nela nenhum trabalho de furação ou fresagem.
