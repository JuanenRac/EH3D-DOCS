# Tutorial: do projeto à fábrica e de volta

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

Pega num produto inventado, um pequeno painel indicador, mete num ficheiro `.eh3d` o que uma fábrica precisa, faz o pacote assinado, faz de fábrica e importa o que regressa. Leia primeiro o [guia de fabrico](../guides/FABRICATION_por.md).

**O que foi verificado:** os passos foram executados num computador com o `eh3d-project` compilado a partir do ramo principal do EH3D-COMMON, sobre o exemplo da pasta [fabrication_example](fabrication_example/), e o `validate.py` do EH3D-SPEC aceita os três pacotes aí guardados. **Nenhuma fábrica, chip, programador ou instrumento participou. O lote que regressa é inventado.** A imagem de firmware não é um programa.

## Antes de começar

Precisa de git, Rust e Python 3.12 ou posterior. A última release do EH3D-COMMON pode ser mais antiga do que estes comandos, por isso compile o programa a partir do ramo principal:

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

O programa fica em `EH3D-COMMON/target/release` (ou na sua pasta target partilhada). Copie as pastas `code`, `firmware`, `assembly`, `test`, `product` e `factory` de `fabrication_example` para uma pasta nova e vazia ao lado de `EH3D-SPEC`, e trabalhe aí. As chaves e pacotes ficam nessa pasta; não publique os ficheiros `.key`.

## 1. Criar o projeto

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

O `validate` termina sem erros. O `list` mostra os cinco ramos. Veja o `firmware/firmware.json`: nomeia a imagem com o tamanho e o SHA-256, e o passo `fuse` está marcado como irreversível, pelo que um programa que programe chips tem de perguntar a uma pessoa em cada unidade.

## 2. Fazer o pacote para a fábrica

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

O `keygen` pede uma palavra-passe para a chave. O primeiro `export` apenas mostra os ficheiros que sairiam e termina com o código 3; nada é escrito. Leia a lista: o perfil `ems` leva `firmware`, `assembly`, `test` e `product`, e não `code`. Avisa que `example-bootloader` é copyleft: se tem de disponibilizar as fontes é uma decisão sua. Envie `factory.eh3d` à fábrica e `owner.key.pub` por outra via.

## 3. Na fábrica

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

A fábrica verifica primeiro a sua assinatura e depois extrai as imagens e o plano de testes. Escreva o identificador que o `info` mostra entre parênteses na primeira linha em `factory/lots/lot-001/lot.json`, no lugar de `@PROJECT_ID@`. `units.jsonl` e `issues.jsonl` têm os resultados inventados: uma unidade passa e outra falha.

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

A fábrica assina com a sua própria chave e devolve `return.eh3d` e `factory.key.pub`. A devolução leva `production` e nada do seu projeto.

## 4. Importar os resultados

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

O primeiro comando mostra o lote, as unidades, a assinatura e a nota do defeito, e termina com o código 3. O segundo importa. Sem `--pubkey` nada é importado. Não use `--accept-unsigned` com resultados reais. Importar retira uma assinatura do projeto, por isso assine-o de novo.

## O mesmo com uma janela ou um servidor

No EH3D-STUDIO, com `fabrication_enabled` ligado no EH3D-SERVER, abra **Projeto e fábrica** e o cartão **Fabrico**: escolha o ficheiro de um projeto, edite os ramos e exporte o pacote. O Studio guarda o pedido do servidor como `prepare.json` e assina-o no seu computador:

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

Depois devolva `sign.json` ao Studio e ele transfere o pacote assinado. Veja [assinar um pacote preparado](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md). Sem servidor, o EH3D-SUITE-LAUNCHER faz o mesmo com a janela ou a linha de comandos (não edita os ramos):

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## O que isto não prova

Um ficheiro válido não é um bom produto. As verificações provam que os ficheiros chegaram como foram escritos e que foram assinados com a chave indicada. Nada aqui programa um chip nem aplica um limite do plano de testes. Um exemplo real com firmware, ainda por experimentar numa placa, é o [piloto do EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_por.md).
