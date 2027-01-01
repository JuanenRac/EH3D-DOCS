# O servidor e os seus clientes

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*Tradução sem revisão de um falante nativo.*

O EH3D-SERVER guarda utilizadores, máquinas e trabalhos, executa os trabalhos nas máquinas e diz a cada cliente como vão. É opcional. **Foi testado contra um simulador; nenhuma máquina foi comandada através dele, e não foi instalado num CM5 real como estas páginas descrevem.** Os documentos de referência estão nesse repositório: `docs/DEPLOY.md` (instalação), `docs/API.md` (comportamento), `docs/openapi.yaml` (rotas) e `docs/AUTH.md` (inícios de sessão).

## 1. Arranque-o

Escolha o pacote do seu sistema ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_por.md)) ou compile-o ao lado do EH3D-DRILLPRO e do EH3D-ROUTEPRO com `cargo build --release`. Copie `server.cfg.example` para `server.cfg` e arranque o `eh3d-server`. Por predefinição escuta em `127.0.0.1:18200`: **só este computador lhe chega**. `eh3d-server --check` verifica as definições sem arrancar.

Para o instalar como serviço num Raspberry Pi CM5 a partir de uma release, siga [o servidor num CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_por.md).

## 2. Crie o administrador

Enquanto o servidor não tem nenhum utilizador, escreve um código de configuração na sua consola.

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

O painel web (abaixo) faz o mesmo a partir de um formulário. Funções: um **viewer** lê; um **operator** também prepara, arranca e confirma trabalhos (parar uma máquina está aberto a qualquer sessão, passo 5); um **administrator** também gere utilizadores, tokens e máquinas.

## 3. Acrescente uma máquina

Uma máquina diz como se chega a ela, com `connection.kind`:

| Tipo | O que é | Trabalhos |
|---|---|---|
| `demo` | um simulador | furação, fresagem de contorno, código G |
| `node` | uma Bungard CCD através do EH3D-NODE-BUNGARD (endereço e token do nó) | furação, fresagem de contorno |
| `grbl` | um controlador GRBL numa porta série do computador do servidor; precisa de um servidor compilado com `--features serial` (os pacotes das releases são compilados assim) | código G |

Comece com `demo`. Um trabalho é primeiro guardado como **ready** (pronto); nunca arranca sozinho. Quando espera por uma resposta (uma troca de ferramenta, uma confirmação antes de o mandril ou o laser ligar), alguém responde.

## 4. O painel web (EH3D-STUDIO)

Descompacte o pacote do Studio numa pasta, defina `studio_dir` em `server.cfg` com essa pasta e reinicie. Abra o endereço do servidor num navegador (`http://127.0.0.1:18200/`).

## 5. Postos: quem pode arrancar uma máquina

Com `auth_start_needs_station` ligado (a predefinição), só uma sessão iniciada num **posto registado** arranca, confirma, retoma ou autoriza um trabalho de uma máquina que se move; qualquer outra sessão é tratada como um telemóvel. Um administrador regista um posto no cartão Stations da página Security do Studio (ou com `POST /api/v1/auth/stations`); a sua chave, que começa por `eh3dst_`, é mostrada uma só vez. **Qualquer sessão pode parar uma máquina**, seja qual for a sua função ou posto. As aplicações de telemóvel também oferecem a paragem a qualquer sessão: o botão que para todas as máquinas e a paragem de uma máquina ou do seu trabalho. A única exceção é uma máquina de um suplemento sem rota de paragem própria, cujo trabalho só um operador pode cancelar; a aplicação encaminha então o visualizador para a paragem de todas as máquinas.

## 6. Programas do computador

Crie um token para cada programa (`POST /api/v1/tokens`; mostrado uma só vez; dura 90 dias salvo indicação em contrário). Um programa que arranca trabalhos de máquina precisa do âmbito `jobs:start` pelo nome.

No DRILLPRO, no ROUTEPRO e no BUNGARD-GUI escreva no ficheiro de máquina:

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

Os outros programas (ISOCAM, STENCILCAM, AUTOLEVEL, CAM-DEBUGGER, programas PHOENIX) têm as suas próprias definições `server_address`, `server_token` e `server_machine`, sobretudo para guardar resultados no servidor ou enviar trabalhos. Os seus README listam as definições.

## 7. Telemóveis e ecrãs táteis

* **EH3D-ANDROID-CONTROL**: escreva o endereço do servidor e a porta 18200 e inicie sessão. Mostra as máquinas e os trabalhos, para um trabalho (pergunta duas vezes), prepara trabalhos e responde a perguntas. Uma versão inicial foi instalada e experimentada num telemóvel; nenhuma versão foi experimentada contra um servidor real.
* **EH3D-IOS-CONTROL**: as mesmas regras, transpostas; a aplicação não foi compilada nem executada.
* **EH3D-NODE-BUNGARD-HMI e EH3D-NODE-HMI-GUI**: ecrãs táteis que são clientes do servidor; o seu firmware não correu num módulo.

Por predefinição, os telemóveis não podem arrancar uma máquina (passo 5).

## 8. Aceder a partir de outros computadores

Defina `listen = 0.0.0.0:18200` ou ligue `network_open`, depois de criar o administrador no próprio computador do servidor. O servidor não faz HTTPS por si: coloque um proxy à frente (`docs/DEPLOY.md` do EH3D-SERVER, secção HTTPS) e mantenha-o dentro da sua própria rede ou de uma VPN. Sem HTTPS, as palavras-passe viajam em claro. Não o abra à internet.

## 9. Coisas opcionais, todas desligadas por predefinição

Vigiar impressoras 3D só em leitura (`printers_enabled`), os nós de colocação de componentes (`pnp_nodes_enabled`), atualizações a partir do Studio (`updates_dir`), anunciar o servidor na rede (`mdns_announce`). `server.cfg.example` descreve cada chave, e o Studio apresenta-as com o seu risco. Faça cópias de segurança de `data_dir`: é toda a memória do servidor.
