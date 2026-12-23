# Tutorial: de uma peça CAD a um ficheiro de impressão 3D

Faça uma caixa para eletrónica com o EH3D-PHOENIX-CAD, divida-a num tabuleiro e numa tampa plana e transforme ambos em código G com o EH3D-PHOENIX-3DP.

*Tradução sem revisão de um falante nativo.*

**O que foi verificado:** todos os comandos abaixo foram executados com os pacotes publicados para Windows (PHOENIX-CAD 0.2.2, PHOENIX-3DP 0.1.9). **Nada foi impresso**, nenhum perfil de impressora foi experimentado numa impressora e nenhum outro CAD nem laminador abriu os ficheiros.

## Antes de começar

Descarregue os dois pacotes e verifique-os: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_por.md) (em inglês). Execute cada programa a partir da sua pasta ou com o caminho completo (no Windows PowerShell, `.\nome`). Todos os comandos aceitam `--lang en|es|de|fr|it|ja|zh|pt`; aqui usa-se `en` para que as mensagens citadas sejam exatas.

## 1. Criar um projeto

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

Os modelos são `box`, `plate`, `frame` e `assembly`. A caixa mede 104 x 64 x 35 mm por fora e 100 x 60 x 30 mm por dentro, com porta USB, ventilação, cantos arredondados, quatro apoios e tampa. `check` lista cada passo como `valid` e diz `It fits` com a folga à volta da placa.

## 2. Alterar uma medida

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` e `width` são as medidas interiores em milímetros. Ponha as suas e volte a executar `check`. O tutorial mantém 100 e 60.

## 3. Retirar o passo da tampa

Com a tampa ativa, o STL exportado é **um único corpo fechado**: a tampa fica unida à caixa. Para imprimir o tabuleiro aberto, guarde uma variante com a tampa desligada e aplique-a:

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` guarda o projeto com o passo `lid` suprimido.

## 4. Exportar e cortar em dois

A parede superior começa em Z = 32 mm (2 mm de fundo e 30 mm de interior). Exporte o STL e corte-o aí:

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` mede 104 x 64 x 32 mm e `lid-flat.stl` 104 x 64 x 3 mm; ambos terminam com `Printable: closed, wound the same way everywhere and holds volume`. **A tampa assim obtida é uma chapa lisa: sem furos para parafusos e sem rebordo de centragem.** Um ficheiro existente só é substituído com `--overwrite`.

Na janela (`eh3d-phoenix-cad box.phoenixproj`) a mesma exportação está no menu **Exportar**.

## 5. Escolher a impressora e verificar o espaço

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

A impressora é um nome da lista; use a sua. `printers` assinala os perfis não verificados.

## 6. Laminar

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

Os processos são `draft`, `standard`, `fine` e `strong`; `--set "key=value;key=value"` altera definições individuais e `--filament ID` escolhe um filamento da lista. Neste exemplo o tabuleiro tem 160 camadas e cerca de 3 h de tempo estimado, a tampa 15 camadas e cerca de 1 h. O tempo é uma estimativa. Uma temperatura ou velocidade acima do limite do perfil é recusada, nunca reduzida; `check-profile` indica os limites que não pôde verificar porque o fabricante não os declara.

## Antes de imprimir

Abra o código G num visualizador e veja as primeiras camadas, confira as linhas iniciais para a sua impressora (`G28`, temperaturas) e fique junto dela no primeiro ensaio. As peças não foram impressas: meça o ajuste da placa e da tampa numa primeira impressão.
