# Primeiros passos, sem nenhuma máquina

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*Tradução sem revisão de um falante nativo.*

Esta página leva um computador do zero até um primeiro resultado. Nada aqui move uma máquina.

## 1. Escolha como obter um programa

* **Um pacote de release** (não é preciso compilador): descarregue-o, verifique-o e descompacte-o: [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_por.md).
* **A partir do código fonte**: precisa do Git e de um conjunto de ferramentas Rust estável (o README de cada repositório indica a versão mais antiga que funciona). Clone os repositórios **lado a lado numa mesma pasta**, porque vários vão buscar código aos vizinhos pelo caminho. O EH3D-COMMON e o EH3D-CORE-LIBS são os vizinhos habituais; o ISOCAM precisa do GERBERVIEWER, o ROUTEPRO precisa do DRILLPRO, o servidor precisa do DRILLPRO e do ROUTEPRO, e o BUNGARD-GUI precisa do COMMON, do DRILLPRO e do ROUTEPRO.

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO` (executado neste repositório) lista e clona aquilo de que um repositório precisa; só foi testado com repositórios de teste.

## 2. Veja um ficheiro de placa

No EH3D-GERBERVIEWER:

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` abre em qualquer navegador web. Com um pacote de release, substitua `cargo run --release --` por `eh3d-gerberview`.

## 3. Gere percursos de isolamento

No EH3D-ISOCAM:

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` termina com o código 1 quando encontra um sítio onde a ferramenta não cabe, e também quando não conseguiu examinar parte da camada.

## 4. Execute o programa de furação no seu simulador

No EH3D-DRILLPRO, execute `run.bat` (Windows) ou `./run.sh` (Linux, macOS). Sem ficheiro de máquina, o trabalho é executado no simulador incorporado. Os ecrãs clássicos usam `Alt` mais a letra destacada para abrir um menu; `Esc` volta atrás.

## 5. Abra uma janela

Os programas compilados com a sua janela abrem-na quando arrancam sem argumentos (a partir do código fonte: `cargo run --release --features gui`, ou o nome do programa de janela que o README indica). Uma pessoa viu no ecrã, a funcionar bem, as janelas do EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (não a sua alteração de segurança mais recente), EH3D-SUITE-LAUNCHER, EH3D-STUDIO e os programas PHOENIX (PCB, PNP, CAD, CNC, LASER e 3DP); as dos restantes programas não foram vistas num ecrã. Ver uma janela nada diz sobre o hardware: não se usou nenhuma máquina, câmara ou impressora. Conte com arestas por limar. Os idiomas são inglês, espanhol, alemão, francês, italiano, japonês, chinês e português europeu. O chinês e o japonês precisam de um tipo de letra CJK no sistema.

## 6. Experimente o servidor com uma máquina simulada

Siga [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_por.md): uma máquina com a ligação `demo` é um simulador.

## Antes de ligar uma máquina verdadeira

Leia [NODES_AND_SAFETY.md](NODES_AND_SAFETY_por.md). Depois comece com a paragem de emergência da máquina ao alcance da mão, o mandril sem broca e sem nenhuma peça na mesa.
