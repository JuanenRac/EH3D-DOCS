# Nós, ecrãs táteis e segurança

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

*Tradução sem revisão de um falante nativo.*

## A regra

**Nenhum programa, nó ou ecrã da suite é um dispositivo de segurança.** A paragem de emergência, os fins de curso, as proteções, o invólucro e os encravamentos pertencem à máquina e são cablados de modo a funcionarem com todos os computadores e placas desligados. O software tenta falhar no sentido de parar e recusar, mas **nada disto foi comprovado em hardware real**: nenhum firmware da suite foi gravado ou executado numa placa.

## As placas

| Placa | Para que serve | Estado |
|---|---|---|
| EH3D-NODE-BUNGARD (ESP32-S3) | põe na rede a porta RS-232 da unidade de controlo de uma Bungard CCD, lê as suas luzes, comanda um mandril | o firmware compila; nunca correu numa placa; a placa de suporte é um desenho no papel |
| EH3D-NODE-BUNGARD-AUX (ESP32-S3) | na cabeça de furação: altura da mesa por laser, velocidade e temperatura do mandril, câmara, anel de LED, uma saída de proteção | o firmware compila; nunca correu; nenhum sensor foi lido |
| EH3D-NODE-BUNGARD-HMI, EH3D-NODE-HMI-GUI (ecrãs ESP32-P4) | painel tátil junto de uma máquina | imagens compiladas; nunca correram num módulo; ainda sem ligação manual a uma máquina |
| EH3D-NODE-PNP-HEAD, EH3D-NODE-PNP-FEEDER | cabeça e alimentadores de fita de uma máquina de colocação de componentes | regras e um simulador; imagens experimentais publicadas, **nunca executadas numa placa** |

## O que faz o nó da máquina quando algo corre mal (testado apenas num computador)

* Sem o token certo não aceita nada que se mova; sem token definido recusa o controlo.
* Os bytes só são aceites enquanto a ligação está armada.
* Uma ligação calada durante 3 segundos (`idle_ms`) ou que cai: a fila é esvaziada, os controladores dos motores desligam-se e a velocidade do mandril passa a 0. Um interruptor, desligado por predefinição, permite-lhe em vez disso terminar o trabalho em fila.
* O seu painel tem um botão de paragem para os administradores.
* Tem uma **entrada física de paragem de emergência, desligada de fábrica** (`machine.estop`): enquanto está desligada, o nó não lê um botão ligado a ela. Ative-a com `estop.enabled` (o painel volta a pedir a palavra-passe), ligue o botão como um anel normalmente fechado à massa através de uma entrada protegida (`docs/WIRING.md`) e experimente-a, carregando no botão e soltando um fio (`docs/HARDWARE_CHECKLIST.md`). Para o mandril e o movimento através do firmware, por isso não substitui o circuito de paragem da máquina. O nó não vê os fins de curso senão através das luzes.
* A ligação não é cifrada. Mantenha os nós numa rede própria.

O nó da cabeça de furação abre a sua saída de proteção quando o mandril está demasiado rápido ou demasiado quente, e conta um sensor de temperatura mudo como quente. Essa saída é um sinal para a linha de paragem da unidade de controlo, não um substituto dela: cable-a de modo que um nó morto pare o mandril.

Um nó de colocação de componentes passa a um estado seguro quando deixa de ouvir o servidor e espera por uma pessoa.

## Primeira configuração de um nó (ainda não experimentada numa placa)

1. Descarregue o `-complete.bin` da **sua placa** e verifique-o ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_por.md)).
2. Grave-o por cabo: `python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`.
3. Ligue-se ao Wi-Fi `EH3D-SETUP-xxxxxx` que o nó abre. A sua palavra-passe é o código de configuração mostrado na consola USB do nó.
4. Abra `http://192.168.4.1/`, crie o administrador e depois configure a rede e, em **Machine**, um token de 8 a 64 caracteres.

Este é o procedimento do EH3D-NODE-BUNGARD (`docs/NODE_FIRMWARE.md`). Os outros nós têm o seu próprio `README.md` e `docs/`. Cada repositório de nó tem também `docs/USER_MANUAL.md` e `docs/WIRING_AND_FLASHING.md`, em oito idiomas; a cablagem deste nó está também em `docs/WIRING.md`.

## Antes do primeiro trabalho numa máquina real

1. Leia `docs/HARDWARE_CHECKLIST.md` de cada placa que usar, e o do EH3D-DRILLPRO para a ligação série. Um teste de paragem falhado significa: não execute nenhum trabalho.
2. Teste a paragem de emergência da própria máquina com tudo ligado, e de novo com o computador desligado.
3. Defina os limites de curso, velocidade e mandril da sua máquina, conservadores no início.
4. Mova cada eixo em pequenos passos sem broca no mandril. Verifique a direção e a distância com uma régua.
5. Execute um trabalho no ar, acima da peça, antes de cortar.
6. Fique junto da máquina, com a paragem ao alcance, até terminar.

## Interruptores conservadores de propósito

Os interruptores de segurança do servidor e as barreiras dos ecrãs (confirmação no ecrã, paragem de hardware retida, ordens faladas desligadas) começam na posição estrita. Um valor errado ou desconhecido num ficheiro de definições é recusado ou volta à predefinição segura. Aliviar um é decisão sua: leia primeiro o que faz.
