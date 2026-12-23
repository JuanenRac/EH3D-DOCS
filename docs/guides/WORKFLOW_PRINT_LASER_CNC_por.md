# Impressão 3D, laser e CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*Tradução sem revisão de um falante nativo.*

**Nada desta página foi executado numa impressora, num laser ou numa CNC verdadeiros, e uma pessoa viu no ecrã as janelas dos programas PHOENIX, a funcionar bem, sem as verificar ponto por ponto.** Um ficheiro que passa uma verificação do programa não é um ficheiro seguro para a sua máquina.

Exemplos resolvidos: [de uma peça CAD a um ficheiro de impressão 3D](../tutorials/TUTORIAL_CAD_TO_3DP_por.md) e [uma placa no laser e na CNC](../tutorials/TUTORIAL_LASER_AND_CNC_por.md).

## Impressão 3D (EH3D-PHOENIX-3DP, `phoenix-3dp`)

Lê STL, OBJ e 3MF, fatia com um pequeno fatiador próprio e escreve código G para os dialetos Marlin, Klipper, RepRapFirmware e Bambu. Os perfis de impressora vêm de dados públicos e nenhum foi testado numa impressora.

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

Uma temperatura ou velocidade acima do que o perfil permite é recusada, não é reduzida. `--process draft|standard|fine|strong` escolhe um processo de partida e `--set "key=value;key=value"` altera definições. As ligações a impressoras (Moonraker, OctoPrint, Bambu) só foram testadas contra simuladores, e a ligação direta a uma impressora Bambu tem todas as ordens desligadas por predefinição. O servidor também pode vigiar impressoras **só em leitura** ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_por.md)).

## Laser (EH3D-PHOENIX-LASER, `phoenix-laser`)

Grava imagens e corta ou preenche desenhos SVG, DXF e LBRN2.

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

Defina a potência, a velocidade, as passagens e a largura do feixe de cada camada no ficheiro de definições (`docs/vector-settings.md` desse repositório); `verify` compara o programa com os limites que lhe der. Faça primeiro a grelha de calibração num retalho. Um laser precisa de um invólucro, dos óculos certos, de uma ventilação adequada ao material e de uma pessoa a vigiar; alguns materiais libertam fumos tóxicos e não podem ser cortados. Nenhum software da suite sabe o que está debaixo do feixe.

## CNC (EH3D-PHOENIX-CNC, `phoenix-cnc`)

A janela comanda por predefinição uma máquina **simulada**: posição, avanço manual, zero, procura da origem, um programa de código G com pausa e paragem e o seu percurso desenhado sobre a mesa.

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

A máquina simulada só aceita movimentos retos: os arcos, os ciclos fixos e a apalpação são verificados e cronometrados no papel, e um programa que os contenha para nessa linha no simulador. Uma porta série só é aberta para GRBL, grblHAL ou Marlin; todos foram testados apenas contra simuladores. A paragem de emergência da janela não é um circuito de segurança.

### Verifique primeiro um programa (EH3D-CAM-DEBUGGER)

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

Indica o tempo (um limite superior), os movimentos rápidos dentro do material, os movimentos fora da mesa, os cortes com o mandril parado e o cabeçote sobre os grampos. Termina com 1 perante um alerta e com 3 quando há apenas avisos.

## De onde vêm os desenhos

O EH3D-PHOENIX-CAD (`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`) faz caixas e peças; nenhum outro programa CAD abriu os seus ficheiros e nada foi impresso ou maquinado a partir deles. Veja `docs/EXPORT.md` desse repositório.
