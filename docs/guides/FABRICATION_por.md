# Fabrico: do projeto à fábrica e de volta

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

Um projeto `.eh3d` pode levar o que outra pessoa precisa para fabricar o produto, e trazer de volta o que foi fabricado. Este guia diz o que entra, quem o pode ver e o que sai. O trabalho com todos os comandos está no [tutorial](../tutorials/TUTORIAL_FABRICATION_por.md), com um exemplo inventado.

**Experimentado apenas em computadores.** Nenhuma fábrica, montador, programador de chips ou instrumento participou, e nenhum lote real regressou. O formato é a versão 1.1 do [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC). Os programas aqui descritos podem ser mais recentes do que a sua última release: veja o CHANGELOG de cada um.

## Os ramos

| Ramo | O que contém |
|---|---|
| `code` | as fontes de cada projeto de software, o comando de compilação como texto, o inventário de licenças |
| `firmware` | as imagens compiladas com tamanho, SHA-256 e endereço, os passos de programação, o inventário de licenças |
| `assembly` | peças, passos de montagem com imagens, binários de aperto |
| `test` | o plano de testes: passos, instrumentos, limites, o firmware usado para testar |
| `production` | lotes e unidades: números de série, o que foi programado e medido, não conformidades |
| `product` | variantes, etiquetas, embalagem, manuais, declarações, peças sobresselentes, endereço de apoio |

Os restantes ramos do projeto (placa, dados de fabrico, colocação, CAD, programas de máquina) não se repetem aqui. Nada de um ramo é compilado, executado ou programado só porque um programa abre o ficheiro. Um limite do plano de testes é informação: não autoriza uma tensão nem um movimento.

## Onde se faz

| Tarefa | EH3D-STUDIO com EH3D-SERVER | EH3D-SUITE-LAUNCHER (sem servidor) | `eh3d-project` do EH3D-COMMON |
|---|---|---|---|
| Escrever os ramos | formulários para `code`, `firmware`, `assembly`, `test`, `product` | apenas os lista | a partir de uma pasta por ramo |
| Fazer um pacote assinado | sim; a assinatura é feita com `eh3d-project sign-request` | sim | sim |
| Cifrar ramos com palavra-passe | ao fazer o pacote | não | `encrypt-branch` |
| Importar os resultados de um lote | sim, com a chave pública da fábrica | sim | sim |
| Aceitar resultados sem assinatura verificada | não é oferecido | apenas com uma opção desligada de origem | apenas com `--accept-unsigned` |

No Studio é o cartão **Fabrico** da página **Projeto e fábrica**. Precisa do interruptor `fabrication_enabled` do servidor, desligado até um administrador o ligar; até lá o servidor responde `409 fabrication_off`. As aplicações de telemóvel e os ecrãs táteis não têm secção de Fabrico.

## Quem vê o quê no servidor

| Ação | Função mínima |
|---|---|
| Ver os ramos, transferir um ficheiro deles, ver o que um pacote levaria | observador |
| Criar um ficheiro, escrever um ramo, fazer e assinar um pacote, examinar e importar resultados | operador |
| O perfil `developer`, ou um pacote com fontes assinaladas | administrador |
| Ler as fontes, ou transferir o ficheiro inteiro de um projeto que as contém | administrador |

Um token precisa ainda dos âmbitos `projects:read` ou `projects:write`, e a pessoa tem de ter acesso ao projeto. O lançador e a linha de comandos não têm funções: quem puder ler o ficheiro pode ler tudo o que não estiver cifrado.

## Fontes, segredos e licenças

* **Fontes** são `code`, o desenho em `cad` e os originais importados em `origin/`. Só saem com o perfil `developer`, ou quando uma pessoa as assinala à mão para essa exportação.
* **Os segredos** são recusados ao escrever um ramo e ao fazer um pacote: chaves privadas, palavras-passe e tokens guardados. Uma verificação de nomes e texto não encontra todos os segredos; veja a lista de ficheiros antes de o enviar.
* **Licenças:** o `firmware` não pode sair sem o seu inventário. Um componente copyleft ou de licença desconhecida é nomeado num aviso. O programa não decide se tem de disponibilizar as fontes.
* **Cifra:** os nomes, tamanhos e a lista de ramos continuam legíveis. Envie a palavra-passe por uma via diferente da do ficheiro. O servidor não cifra `common`, `firmware` nem `production`.
* **Dados pessoais** não são permitidos em `production`: operadores e postos são códigos. Uma nota é texto livre, por isso leia as que receber.

## O pacote para a fábrica

| Perfil | Ramos que leva |
|---|---|
| `pcb-fab` | `manufacturing`, e `pcb` se o acrescentar |
| `assembly` | `manufacturing`, `pnp`, `assembly`, e `pcb` se o acrescentar |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` |
| `developer` | todos os ramos, fontes incluídas |
| `return` | apenas `production` (o que a fábrica devolve) |

Um perfil leva apenas os ramos que o projeto tem. O pacote é um ficheiro novo; o projeto não muda. É mostrado antes de ser escrito e assinado com a chave Ed25519 do proprietário, no computador dele. A chave secreta nunca é enviada ao servidor e o navegador nunca a pede. Entregue à fábrica a chave pública (o ficheiro `.pub`) por uma via diferente da do pacote.

## Lotes e resultados

A fábrica devolve um ficheiro por lote, assinado com a sua própria chave. O proprietário importa-o: um lote de outro projeto é recusado, uma devolução sem assinatura verificável com a chave indicada é recusada, e um lote já existente com outro conteúdo só é substituído se o disser. Importar retira a assinatura do projeto: assine-o de novo.

## O que não faz

Não programa chips, não comanda instrumentos de teste nem verifica que a fábrica fez o que o plano diz. Os resultados de programação são o que a fábrica escreveu. Programar por cabo não verifica a assinatura de uma imagem, salvo se o próprio chip o fizer. Uma assinatura diz quem fez o ficheiro, não que o produto é seguro ou cumpre uma norma. Um exemplo com firmware real é o [piloto de fabrico do EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_por.md); o ensaio numa placa está por fazer.
