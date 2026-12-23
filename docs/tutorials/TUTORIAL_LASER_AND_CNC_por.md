# Tutorial: uma chapa no laser e na CNC

Prepare a mesma chapa pequena (com um furo e um painel) para um laser com o EH3D-PHOENIX-LASER e para uma CNC com o EH3D-PHOENIX-CNC, verificando cada programa antes de algo se mexer.

*Tradução sem revisão de um falante nativo.*

**O que foi verificado:** todos os comandos abaixo foram executados com os pacotes publicados para Windows (PHOENIX-LASER 0.2.4, PHOENIX-CNC 0.3.3, CAM-DEBUGGER 0.1.5), sobre ficheiros e simuladores. **Nada foi queimado nem fresado e nenhum controlador real foi ligado**, também para o modo laser `$32=1`.

## Antes de começar

Descarregue os pacotes e verifique-os: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_por.md) (em inglês). O pacote do laser traz a pasta `examples` usada aqui (`plate.svg`, `plate.dxf`, `plate.cfg`, `safety.cfg`); a parte CNC usa também o seu `plate.dxf`. Execute os comandos na pasta que contém `examples`, com os programas no `PATH` ou escritos com o caminho completo.

Um laser precisa de resguardo fechado, óculos para o seu comprimento de onda, extração e uma pessoa a vigiar. Uma CNC precisa das suas proteções, da paragem de emergência e da peça bem fixa. Nenhum software da suite é um sistema de segurança.

## Parte 1: laser

### 1. Modo laser do controlador

Um controlador GRBL tem de estar em modo laser, `$32=1`, e `$30` tem de ser a potência máxima do programa (1000 em `plate.cfg`). Com `$32=0` o feixe pode ficar ligado com a cabeça parada. Guarde num ficheiro de texto a resposta do controlador a `$$` e verifique-a (nada é enviado à máquina):

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

Com `$32=0` termina com `1` e indica que o modo laser está desligado. Defina `$32=1` com o seu próprio programa de envio; `phoenix-laser grbl laser-mode on` só o faz num controlador com porta de rede (`--address HOST:PORT --confirm-write --confirm-dangerous`) e só foi experimentado num simulador (`--simulator`).

### 2. Quadrados de ensaio num retalho

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

Escreve 12 quadrados, potências de 20 a 80 % contra 1000 a 3000 mm/min. Queime-os num retalho do seu material e escreva a potência e a velocidade escolhidas nas camadas do ficheiro `.cfg`.

### 3. Criar o programa

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` diz o que faz cada cor: aqui o vermelho é cortado a 90 % e 300 mm/min em duas passagens e o azul gravado a 25 %. `verify` termina com `verdict: pass`.

Porquê `--origin 40,40`: sem ele a compensação do corte leva-o a -0.1 mm, fora da mesa, e `safety.cfg` proíbe ainda queimar numa zona de grampo de 0 a 25 mm; `verify` diz então `verdict: FAIL` e os motivos. Ponha a sua mesa (`bed_x_mm`, `bed_y_mm`) e as suas zonas no ficheiro de definições.

`plate.cfg` baixa Z 0,1 mm em cada passagem de corte (`focus_step = -0.1`). Retire essa linha se a sua máquina não tiver eixo Z controlado por software.

### 4. Enquadrar e depois queimar

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang pt
```

`frame.nc` percorre o retângulo do trabalho com o laser desligado (38,2 x 23,2 mm em 39,9, 39,9). Execute-o primeiro e veja para onde vai a cabeça. `checklist` imprime os passos de um primeiro arranque para uma pessoa assinalar. Depois envie `plate.nc` com o programa que usa para o seu controlador.

## Parte 2: CNC

### 5. Um programa a partir do desenho

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` lê 3 percursos e escreve cortes ao longo deles, com 1 mm de profundidade em duas passagens de 0,5 mm (`import_depth`, `import_pass`, `import_feed` nas definições de movimento). A fresa segue a própria linha: o raio não é compensado. `--report` termina com `1` e avisa que se corta **com o fuso parado** e que o programa não tem fim.

### 6. Acrescentar o fuso e o fim

Abra `part.nc` num editor de texto. Ponha estas duas linhas no início:

```text
M3 S10000
G4 P2
```

e estas duas no fim:

```text
M5
M30
```

Guarde como `part-run.nc`. Use a rotação adequada à sua ferramenta e material.

### 7. Verificar

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

O relatório diz `Nothing looks wrong` e o `eh3d-camdebug` diz `no findings`: 38 x 23 mm, Z de -1 a 5 mm. Acrescente `--clamp X0,Y0,X1,Y1,ALTURA` por cada grampo. Estas verificações leem o ficheiro; não conhecem o seu material nem a sua ferramenta.

### 8. Experimentar na máquina simulada

```bash
phoenix-cnc part-run.nc
```

A janela comanda uma máquina **simulada** enquanto não lhe der uma porta. Prima **Iniciar**; **Pausa**, **Retomar** e **Parar programa** atuam sobre a execução. Um controlador GRBL real escolhe-se com `--grbl PORTA` (numa compilação com suporte série) e precisa também de `--start-real` juntamente com `--start`. Todos os dialetos de controlador foram experimentados apenas em simuladores. Antes do primeiro corte real: defina o zero sem a ferramenta tocar na peça (**Zero XYZ**), faça uma passagem acima do material e mantenha a mão na paragem de emergência.

## O programa laser no CAM-DEBUGGER

`eh3d-camdebug check plate.nc --laser --table 300,200` também lê um programa laser. Por causa dos passos em Z de `focus_step`, assinala movimentos rápidos abaixo da superfície (Z = 0 é tomado como o topo do material): vem dos passos de focagem, por isso avalie-o sabendo onde está o seu zero de Z.
