# Tutorial: o servidor num Raspberry Pi CM5

Vai instalar o EH3D-SERVER a partir de uma release publicada num CM5, como serviço que arranca com o computador, com o painel web, cópias de segurança e atualizações.

*Tradução sem revisão de um falante nativo.*

**O que foi verificado:** os passos vêm do código, dos ficheiros de `deploy/` e de `docs/DEPLOY.md` do EH3D-SERVER. A release 0.3.7 foi descarregada num PC: as assinaturas e a soma estão corretas, e foram lidos o conteúdo e as bibliotecas que o programa exige. **Nenhum comando desta página foi executado num CM5** e nenhuma máquina foi ligada. O servidor não é um sistema de segurança.

## O que esta página não sabe

O código e os ficheiros de instalação nada dizem sobre a placa de suporte, os seus pinos ou cablagem, o armazenamento, a preparação do sistema operativo, a rede (endereços, nomes, Wi-Fi, firewall) nem a localização das máquinas. Essas decisões são suas. `cm5.local`, `CODE`, `NAME` e `A-LONG-PASSWORD` são valores a substituir.

## 1. Verificar o computador

`uname -m` tem de responder `aarch64` e `ldd --version` tem de mostrar glibc **2.39 ou posterior**: o programa da release exige-a. Um sistema baseado em Debian 13 (trixie) tem uma suficiente; um baseado em Debian 12 (bookworm) tem a 2.36 e o programa não arranca nele. Nesse caso compile-o no CM5 (secção 11). Os comandos são para um sistema com `systemd` e `apt`.

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. Descarregar a release

Escreva em `V` o número da release mais recente do servidor ([releases](https://github.com/JuanenRac/EH3D-SERVER/releases)); esta página foi escrita com a 0.3.7. Execute as secções 2 a 4 no mesmo terminal, que mantém `V` e `P`.

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. Verificar quem a fez

A linha com a chave é a de [RELEASE_KEY.md](../RELEASE_KEY.md). Continue apenas se as duas assinaturas disserem `Good "eh3d-release" signature`, a soma disser `OK` e o registo nomear `JuanenRac/EH3D-SERVER` e a sua versão. O último comando entrega a chave ao assistente de atualizações da secção 10.

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. Instalar o serviço

As três pastas têm de existir antes do primeiro arranque, incluindo `/var/lib/eh3d-updates` mesmo que nunca use as atualizações: a unidade declara-as como graváveis e o `systemd` não a arranca sem elas. `--check` lê as definições sem arrancar. O serviço corre como o utilizador `eh3d`, no grupo `dialout` para as portas série; se o seu sistema não tiver esse grupo, altere `SupplementaryGroups` na unidade. O programa da release é compilado com suporte de porta série para controladores GRBL.

```bash
tar -xzf $P.tar.gz
sudo useradd --system --home /var/lib/eh3d-server eh3d
sudo install -d -o eh3d /var/lib/eh3d-server /var/lib/eh3d-updates /etc/eh3d-server
sudo install -d /opt/eh3d-server
sudo install -m 755 $P/eh3d-server /opt/eh3d-server/
echo $V | sudo tee /opt/eh3d-server/.eh3d-version
cp $P/server.cfg.example server.cfg
sed -i 's|^data_dir = data$|data_dir = /var/lib/eh3d-server|' server.cfg
sudo install -m 600 -o eh3d server.cfg /etc/eh3d-server/server.cfg
sudo -u eh3d /opt/eh3d-server/eh3d-server --config /etc/eh3d-server/server.cfg --check
sudo install -m 644 $P/deploy/eh3d-server.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-server
systemctl status eh3d-server
```

## 5. Criar o administrador

Enquanto não houver utilizadores, o servidor escreve um código de configuração no seu diário. Coloque-o no lugar de `CODE`. A palavra-passe tem pelo menos 8 caracteres; um comando com palavra-passe fica no histórico da consola. O último comando responde `ok`, ou `degraded` quando há um problema com a pasta de dados.

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Acrescentar o painel web (opcional)

Escreva em `W` a release mais recente do [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases); esta página foi escrita com a 0.3.3. O Studio fica depois no endereço do servidor.

```bash
mkdir -p ~/eh3d-release/studio && cd ~/eh3d-release/studio
W=0.3.3
U=https://github.com/JuanenRac/EH3D-STUDIO/releases/download/v$W
for f in eh3d-release.json eh3d-release.json.sig eh3d-studio-$W.tar.gz eh3d-studio-$W.tar.gz.sha256 eh3d-studio-$W.tar.gz.sig; do curl -fLO $U/$f; done
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-studio-$W.tar.gz.sig < eh3d-studio-$W.tar.gz
sha256sum -c eh3d-studio-$W.tar.gz.sha256
sudo install -d /opt/eh3d-studio
sudo tar -xzf eh3d-studio-$W.tar.gz --no-same-owner -C /opt/eh3d-studio
sudo sed -i 's|^studio_dir =$|studio_dir = /opt/eh3d-studio|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
cd ~/eh3d-release/server
```

## 7. Aceder a partir de outros computadores

Após a instalação só o próprio CM5 chega ao servidor (`127.0.0.1:18200`). Escolha uma das duas formas, depois de criar o administrador. Mantenha-o dentro da sua rede ou de uma VPN e não o abra à internet.

### HTTP sem cifra

As palavras-passe circulam em texto simples.

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### HTTPS com Caddy

Deixe `listen` em `127.0.0.1:18200`. No ficheiro, escreva o nome do seu CM5 onde diz `cm5.local`. Copie `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` para cada dispositivo e marque-o como fidedigno. Atrás do proxy defina também `trust_forwarded_for = true` (ou `login_ip_limit = 0`) em `server.cfg` e reinicie o servidor.

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. Cópias noturnas (recomendado)

O temporizador copia a pasta de dados todas as noites e guarda 14 cópias. Contêm hashes de palavras-passe e tokens dos nós: mantenha-as privadas e copie-as para outro disco.

```bash
sudo install -d -o eh3d -m 700 /var/backups/eh3d-server
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-backup.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/backup.cfg.example /etc/eh3d-server/backup.cfg
sudo install -m 644 $P/deploy/eh3d-backup.service $P/deploy/eh3d-backup.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-backup.timer
sudo systemctl start eh3d-backup.service
sudo ls -l /var/backups/eh3d-server
```

## 9. Máquinas, postos e telemóveis

Siga [O servidor e os seus clientes](../guides/SERVER_AND_CLIENTS_por.md) (em inglês). Comece com uma máquina `demo`.

## 10. Atualizações a partir do Studio (opcional)

O assistente corre como root, precisa de acesso ao GitHub e instala apenas releases assinadas, quando um administrador o pede. Ver [UPDATING.md](../UPDATING.md).

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. Se o programa da release não arrancar

Compile-o no CM5 a partir do código: os repositórios EH3D-SERVER, EH3D-COMMON, EH3D-DRILLPRO, EH3D-ROUTEPRO e EH3D-CORE-LIBS lado a lado, os vizinhos nos commits indicados em `.github/workflows/release-binaries.yml` da versão pretendida, e depois `cargo build --release --features serial` no EH3D-SERVER. Instale `target/release/eh3d-server` no lugar do programa do pacote. Isto não foi experimentado num CM5.

## Se algo falhar

| O que vê | O que verificar |
|---|---|
| ``version `GLIBC_2.39' not found`` | o computador tem uma glibc mais antiga: secção 11 |
| `status=226/NAMESPACE` | falta uma das três pastas da secção 4 |
| outros computadores não recebem resposta | `listen` continua em `127.0.0.1:18200`: secção 7 |
| `403 https_required` | HTTP sem cifra a partir de um endereço fora de uma rede privada: use HTTPS |
| qualquer outra coisa | `journalctl -u eh3d-server` diz porque o serviço parou |
