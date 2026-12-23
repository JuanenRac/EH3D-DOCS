# Códigos de saída e resolução de problemas

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

*Tradução sem revisão de um falante nativo.*

## Códigos de saída das ferramentas de linha de comandos

| Código | Significado |
|---|---|
| `0` | feito |
| `1` | não feito: uma verificação encontrou algo ou não conseguiu decidir, ou um ficheiro não pôde ser lido ou escrito |
| `2` | uso incorreto: uma opção ou comando desconhecido, ou falta algo |
| `3` | feito com avisos (por exemplo `eh3d-camdebug`, ou uma importação do `phoenix` que deixou algo de fora) |
| `10` | há algo a fazer (o atualizador: há uma atualização disponível) |

Nem todos os programas seguem ainda a tabela; [CONVENTIONS.md](../CONVENTIONS.md) lista as diferenças. **Leia as últimas linhas da saída**, que dizem o que falhou. Num script, trate qualquer código diferente de 0 (e de 3, se os avisos forem aceitáveis para si) como uma paragem.

## Programas

| O que vê | Causa e o que fazer |
|---|---|
| Uma compilação falha porque falta uma pasta `EH3D-...` | Clone esse repositório ao lado deste ([GETTING_STARTED.md](GETTING_STARTED_por.md)) |
| Um ficheiro de furação é recusado: sem formato numérico | O ficheiro não diz como os seus números estão escritos. Confirme no programa que o fez e indique `--drill-format` (`mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz`); uma escolha errada desloca os furos |
| Um erro indica uma linha de um ficheiro de definições | Uma chave desconhecida, repetida ou fora do intervalo: corrija essa linha |
| `check` ou `simulate` termina com 1 mas não lista nenhum problema | O resultado é inconclusivo: não foi possível examinar parte do ficheiro |
| O ficheiro de saída já existe | Vários programas nunca escrevem por cima de um ficheiro: escolha outro nome ou use a opção `--force` ou `--overwrite`, se o programa a tiver |
| O trabalho corre mas nenhuma máquina se move | Não há ficheiro de máquina, ou `connection = demo`: isso é o simulador |
| Quadrados vazios em vez de texto chinês ou japonês | Instale um tipo de letra CJK |
| Nenhuma janela no Linux | Uma janela precisa de X11 ou Wayland; por SSH use a versão `console` do DRILLPRO ou do ROUTEPRO |
| Um projeto diz que está desatualizado | O trabalho mudou depois de o resultado ser feito: volte a fazer o resultado |

## Servidor

Os erros da API são `{"error": "code", "detail": "..."}`.

| O que vê | Causa e o que fazer |
|---|---|
| Outros computadores não se conseguem ligar | Por predefinição escuta apenas neste computador: veja `listen` e `network_open` |
| Sai com 1 no arranque | A porta está ocupada ou a pasta de dados não pode ser aberta |
| Sai com 2 | Uma definição ou um ficheiro não passou a verificação: execute `eh3d-server --check` |
| `403 https_required` | O cliente não está numa rede privada: use o proxy HTTPS |
| `429 throttled` | Demasiadas palavras-passe erradas: espere |
| `403 forbidden` / `forbidden_scope` | A função é demasiado baixa / o token não tem o âmbito |
| Um telemóvel ou um navegador novo não consegue arrancar um trabalho | Não é um posto registado ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_por.md)) |
| `409 machine_busy` | Um trabalho de cada vez numa máquina |
| `422 wrong_machine` | Esse tipo de trabalho não pode ir para esse tipo de ligação |
| `409 question_changed` | O trabalho agora pergunta outra coisa: leia de novo e responda a essa |
| `422 paths_changed` | As definições da máquina mudaram desde que o trabalho foi feito: veja os novos percursos e arranque de novo |
| `422 no_work` | Todas as ferramentas ou furos ficaram de fora |
| Um trabalho de código G numa máquina `grbl` falha de imediato | O servidor foi compilado sem `--features serial` |
| O `status` de `/api/v1/health` é `degraded` | O disco não aceita ficheiros, ou uma thread falhou: leia o registo e reinicie |

Todos os códigos do servidor estão listados em `docs/error-codes.json` do EH3D-SERVER, e as famílias de códigos da suite em [ERROR_CODES.md](../ERROR_CODES.md).

## Nós

| O que vê | Causa e o que fazer |
|---|---|
| O nó recusa o controlo | Sem token definido, ou token errado |
| O painel responde `409 machine_armed` | Um programa detém a máquina: não guarda definições até ele a libertar |
| Perdeu a palavra-passe | Mantenha BOOT premido oito segundos dentro dos primeiros trinta após ligar: as definições e os utilizadores são apagados (EH3D-NODE-BUNGARD) |
| O nó volta a abrir `EH3D-SETUP-...` | Esteve algum tempo sem obter endereço: configure a rede de novo |

Isto vem da documentação do firmware, que não correu numa placa.

## Uma transferência que não passa a verificação

Não a execute. Descarregue-a de novo da página de releases do repositório e verifique a chave que usou ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_por.md)).

## Comunicar um problema

Abra uma issue no repositório do programa com a versão, o comando, a saída e um pequeno ficheiro inventado que o mostre. Não cole placas reais, tokens nem palavras-passe. Comunique uma vulnerabilidade em privado (`SECURITY.md` do repositório).
