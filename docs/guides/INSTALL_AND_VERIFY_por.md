# Instalar uma release e verificar a transferência

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*Tradução sem revisão de um falante nativo.*

## O que contém uma release

| Ficheiro | O que é |
|---|---|
| o pacote | um programa (`.zip` para Windows, `.tar.gz` para Linux e macOS), uma imagem de firmware (`.bin`), a aplicação Android (`.apk`), as páginas do Studio ou um arquivo do código fonte |
| `<package>.sha256` | o SHA-256 desse pacote: mostra que o ficheiro chegou inteiro |
| `<package>.sig` | uma assinatura OpenSSH desse pacote: mostra quem o fez (a aplicação Android não tem uma própria, é o registo que a assina) |
| `eh3d-release.json` | o registo: o repositório, a versão e cada ficheiro com a sua arquitetura, tamanho e SHA-256 |
| `eh3d-release.json.sig` | a assinatura do registo |
| `SHA256SUMS` | em muitas releases, não em todas: o SHA-256 dos outros ficheiros da release numa só lista |

Cada pacote tem o seu próprio `.sha256`, e o registo lista-os todos. `SHA256SUMS` não está assinado: tal como um `.sha256`, só mostra que um ficheiro chegou inteiro, por isso não substitui a verificação das assinaturas abaixo. As releases publicadas antes de o registo existir só têm o `.sha256` e o `.sig` de cada ficheiro.

## Que pacote

| Tem | Escolha o ficheiro que termina em |
|---|---|
| Windows de 64 bits (32 bits) | `windows-x86_64.zip` (`windows-x86.zip`) |
| Linux num PC | `linux-x86_64.tar.gz` |
| Linux num CM5 ou noutro ARM de 64 bits | `linux-aarch64.tar.gz` (publicado para o servidor) |
| macOS em Apple silicon (Intel) | `macos-arm64.tar.gz` (`macos-x86_64.tar.gz`) |
| um nó ou um ecrã tátil | `-complete.bin` para a primeira gravação por cabo, `-app.bin` para atualizar a partir do painel do nó; o nome também diz que placa (`s3-eth`, `s3-wifi`, `p4`) |

Nem todos os repositórios publicam todos os sistemas. O DRILLPRO e o ROUTEPRO publicam também pacotes `console` que correm num terminal.

## Verifique-o

1. Coloque o pacote e os outros quatro ficheiros numa pasta.
2. Guarde a chave pública das releases num ficheiro chamado `allowed_signers`. A linha a guardar, e a sua impressão digital, estão em [RELEASE_KEY.md](../RELEASE_KEY.md). Tire-a deste repositório, não da pasta que descarregou.
3. A forma fácil, com Python e `ssh-keygen`, a partir de uma cópia deste repositório:

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS` (código de saída 0) significa que cada ficheiro da pasta está garantido: coincide com o seu `.sha256`, o seu `.sig` é uma assinatura válida da chave e concorda com o registo assinado. Um ficheiro que nada garante (acrescentado à pasta, ou uma pasta dentro dela) é nomeado e faz falhar a verificação. Um ficheiro que o registo nomeia e que não está na pasta só dá um aviso (`WARNING`) com `--dir`, e faz falhar com `--repo` e `--all`. O código de saída 1 significa que algo está errado e cada linha diz o quê; 2 é um uso incorreto.

4. À mão, no Linux ou no macOS:

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

No Windows PowerShell, que não tem a redireção `<`:

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

A resposta tem de ser `Good "eh3d-release" signature`. Depois abra `eh3d-release.json` e verifique que indica o repositório e a versão que queria, e o seu ficheiro com o respetivo SHA-256. Se algo não coincidir, não execute o ficheiro.

A assinatura é verificada por si, não pelo sistema operativo: não é um certificado de assinatura de código do Windows nem do macOS.

## Instale

Um programa de secretária não precisa de instalador: descompacte o arquivo numa pasta sua e execute o programa que está lá dentro. Mantenha juntos os ficheiros da pasta (alguns pacotes trazem ao lado do programa uma biblioteca para ficheiros PDF, exemplos de configuração ou guias).

* **Servidor e painel web**: [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_por.md) e `docs/DEPLOY.md` do EH3D-SERVER.
* **Aplicação Android**: verifique a pasta como acima e depois instale o `.apk`, permitindo a instalação a partir dessa origem. Uma atualização só se instala por cima da aplicação antiga quando ambas estão assinadas com a mesma chave Android.
* **Aplicação para iPhone**: não há pacote para instalar; tem de ser compilada num Mac com Xcode, e nunca foi compilada nem executada como aplicação completa.
* **Firmware dos nós**: [NODES_AND_SAFETY.md](NODES_AND_SAFETY_por.md). Nenhuma imagem foi executada numa placa.

## Atualizações

Como se atualizam o CM5, um PC de desenvolvimento e a interface moderna está em [UPDATING.md](../UPDATING.md), e o trabalho a partir de uma pasta de releases sem o GitHub em [LOCAL_WORK.md](../LOCAL_WORK.md). Nenhum deles atualizou ainda uma instalação real.
