# Onde estão as definições

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*Tradução sem revisão de um falante nativo.*

A maioria dos ficheiros são linhas simples `key = value`, com `#` a iniciar um comentário. Na maioria dos programas, uma chave desconhecida ou um valor fora do intervalo é um erro que indica a linha; os ecrãs dos nós, pelo contrário, mantêm a predefinição segura e dizem que linha não puderam usar. Uma opção da linha de comandos costuma prevalecer sobre o ficheiro.

| Programa | Ficheiro ou local | Como ver todas as chaves |
|---|---|---|
| EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (como se chega à máquina, velocidades, rampas) | o ficheiro de máquina: `%APPDATA%\EH3D\machine.cfg` (Windows), `~/.config/eh3d/machine.cfg` (Linux, macOS), ou `--connection FILE`. Sem o ficheiro predefinido, o trabalho corre no simulador | `machine.cfg.example` no pacote; `docs/CONNECTION.md` do EH3D-DRILLPRO |
| Configuração clássica e tabelas de ferramentas | `DRILLPRO.DCF`, `DRILLPRO.DTD`, `ROUTEPRO.RCF`, `ROUTEPRO.RTD` na pasta `--data` | os ficheiros do pacote |
| Formato numérico escolhido para os ficheiros de furação | `DRILLPRO.FMT` na pasta de dados | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE` (`stencil.cfg`) | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`, `docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`; os perfis de impressora são ficheiros do mesmo tipo | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`, `phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | ficheiros em `config/` (regras, perfis de exportação e outros) | a página de `docs/` de cada função |
| EH3D-TOOL-MANAGER, EH3D-SUITE-LAUNCHER | `tools.cfg`, `launcher.cfg` | o ficheiro `.example` do pacote |
| EH3D-SERVER | `server.cfg` ao lado, ou `--config FILE`; as alterações feitas na página Security são guardadas em `policy.json` da pasta de dados e prevalecem sobre o ficheiro | `server.cfg.example`, `docs/settings-contract.json` |
| EH3D-STUDIO | sem ficheiro: idioma, tema e atualização ficam no navegador | as suas Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | o README do EH3D-UPDATER |
| Nós | um documento na flash, editado no painel web do nó | o README do nó |
| Ecrãs táteis | `hmi.cfg` na partição `config` do módulo | `hmi.cfg.example` |
| Aplicações de telemóvel | dentro da aplicação: endereço do servidor e início de sessão | - |

O EH3D-CAM-DEBUGGER não tem ficheiro de definições próprio além do da ligação ao servidor; os seus limites são opções da linha de comandos.

## Chaves da ligação ao servidor

Os programas que falam com o servidor usam `server_address` (`host:port`; vazio significa desligado), `server_token` e `server_machine`, no seu próprio ficheiro de definições ou no ficheiro de máquina. **Um ficheiro que contém um token é um segredo**: não o partilhe nem o anexe a um relatório.
