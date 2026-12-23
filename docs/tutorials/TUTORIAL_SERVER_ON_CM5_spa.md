# Tutorial: el servidor en una Raspberry Pi CM5

Instalará EH3D-SERVER desde una release publicada en una CM5, como servicio que arranca con el equipo, con su panel web, copias de seguridad y actualizaciones.

*Traducción sin revisión de un hablante nativo.*

**Qué se ha comprobado:** los pasos salen del código, de los ficheros de `deploy/` y de `docs/DEPLOY.md` de EH3D-SERVER. La release 0.3.7 se descargó en un PC: sus firmas y su suma son correctas, y se leyeron su contenido y las bibliotecas que pide su programa. **Ninguna orden de esta página se ha ejecutado en una CM5** y no se conectó ninguna máquina. El servidor no es un sistema de seguridad.

## Lo que esta página no sabe

El código y los ficheros de despliegue no dicen nada de la placa portadora, sus pines o cableado, el almacenamiento, la preparación del sistema operativo, la red (direcciones, nombres, wifi, cortafuegos) ni la ubicación de las máquinas. Eso lo decide usted. `cm5.local`, `CODE`, `NAME` y `A-LONG-PASSWORD` son marcadores que debe sustituir.

## 1. Comprobar el equipo

`uname -m` debe decir `aarch64` y `ldd --version` debe mostrar glibc **2.39 o posterior**: el programa de la release la exige. Un sistema basado en Debian 13 (trixie) trae una suficiente; uno basado en Debian 12 (bookworm) trae la 2.36 y el programa no arranca en él. En ese caso compílelo en la CM5 (sección 11). Las órdenes son para un sistema con `systemd` y `apt`.

```bash
uname -m
ldd --version
sudo apt update
sudo apt install python3 openssh-client curl
```

## 2. Descargar la release

Escriba en `V` el número de la release más reciente del servidor ([releases](https://github.com/JuanenRac/EH3D-SERVER/releases)); esta página se escribió con la 0.3.7. Ejecute las secciones 2 a 4 en el mismo terminal, que conserva `V` y `P`.

```bash
mkdir -p ~/eh3d-release/server && cd ~/eh3d-release/server
V=0.3.7
P=eh3d-server-$V-linux-aarch64
U=https://github.com/JuanenRac/EH3D-SERVER/releases/download/v$V
for f in eh3d-release.json eh3d-release.json.sig $P.tar.gz $P.tar.gz.sha256 $P.tar.gz.sig; do curl -fLO $U/$f; done
```

## 3. Comprobar quién la hizo

La línea con la clave es la de [RELEASE_KEY.md](../RELEASE_KEY.md). Siga solo si las dos firmas dicen `Good "eh3d-release" signature`, la suma dice `OK` y el registro nombra `JuanenRac/EH3D-SERVER` y su versión. La última orden entrega la clave al ayudante de actualizaciones de la sección 10.

```bash
echo 'eh3d-release ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILidTpyj1I0Eegn/A2tt+ATI9kbY74PhtPxKbQfszYHl' > ~/eh3d-release/allowed_signers
S=~/eh3d-release/allowed_signers
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
ssh-keygen -Y verify -f $S -I eh3d-release -n eh3d-release -s $P.tar.gz.sig < $P.tar.gz
sha256sum -c $P.tar.gz.sha256
cat eh3d-release.json
sudo install -m 644 $S /etc/eh3d-update.signers
```

## 4. Instalar el servicio

Las tres carpetas deben existir antes del primer arranque, también `/var/lib/eh3d-updates` aunque no use nunca las actualizaciones: la unidad las declara como escribibles y `systemd` no la arranca sin ellas. `--check` lee los ajustes sin arrancar. El servicio se ejecuta como el usuario `eh3d`, en el grupo `dialout` para los puertos serie; si su sistema no tiene ese grupo, cambie `SupplementaryGroups` en la unidad. El programa de la release está compilado con soporte de puerto serie para controladores GRBL.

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

## 5. Crear el administrador

Mientras no hay usuario, el servidor escribe un código de configuración en su diario. Póngalo en lugar de `CODE`. La contraseña tiene al menos 8 caracteres; una orden con contraseña queda en el historial del intérprete. La última orden responde `ok`, o `degraded` cuando algo falla con la carpeta de datos.

```bash
sudo journalctl -u eh3d-server | grep SETUP
curl -X POST http://127.0.0.1:18200/api/v1/setup -H 'content-type: application/json' \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
curl http://127.0.0.1:18200/api/v1/health
```

## 6. Añadir el panel web (opcional)

Escriba en `W` la release más reciente de [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO/releases); esta página se escribió con la 0.3.3. Studio queda entonces en la dirección del servidor.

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

## 7. Acceder desde otros equipos

Tras la instalación solo la propia CM5 llega al servidor (`127.0.0.1:18200`). Elija una de las dos formas, después de crear el administrador. Manténgalo dentro de su red o de una VPN y no lo abra a internet.

### HTTP sin cifrar

Las contraseñas viajan en claro.

```bash
sudo sed -i 's|^listen = 127.0.0.1:18200$|listen = 0.0.0.0:18200|' /etc/eh3d-server/server.cfg
sudo systemctl restart eh3d-server
```

### HTTPS con Caddy

Deje `listen` en `127.0.0.1:18200`. En el fichero, escriba el nombre de su CM5 donde dice `cm5.local`. Copie `/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt` a cada dispositivo y márquelo como de confianza. Detrás del proxy ponga además `trust_forwarded_for = true` (o `login_ip_limit = 0`) en `server.cfg` y reinicie el servidor.

```bash
sudo apt install caddy
sudo cp $P/deploy/Caddyfile.example /etc/caddy/Caddyfile
sudoedit /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. Copias nocturnas (recomendado)

El temporizador copia la carpeta de datos cada noche y conserva 14 copias. Contienen hashes de contraseñas y tokens de nodos: manténgalas privadas y cópielas a otro disco.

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

## 9. Máquinas, puestos y teléfonos

Siga [El servidor y sus clientes](../guides/SERVER_AND_CLIENTS_spa.md) (en inglés). Empiece con una máquina `demo`.

## 10. Actualizaciones desde Studio (opcional)

El ayudante se ejecuta como root, necesita acceso a GitHub e instala solo releases firmadas, cuando un administrador lo pide. Vea [UPDATING.md](../UPDATING.md).

```bash
sudo install -d /usr/local/lib/eh3d
sudo install $P/deploy/eh3d-update.py /usr/local/lib/eh3d/
sudo install -m 644 $P/deploy/eh3d-update.service $P/deploy/eh3d-update.path /etc/systemd/system/
sudo sed -i 's|^updates_dir =$|updates_dir = /var/lib/eh3d-updates|' /etc/eh3d-server/server.cfg
sudo systemctl daemon-reload
sudo systemctl enable --now eh3d-update.path
sudo systemctl restart eh3d-server
```

## 11. Si el programa de la release no arranca

Compílelo en la CM5 desde el código: los repositorios EH3D-SERVER, EH3D-COMMON, EH3D-DRILLPRO, EH3D-ROUTEPRO y EH3D-CORE-LIBS uno al lado de otro, los hermanos en los commits que nombra `.github/workflows/release-binaries.yml` de la versión que quiera, y luego `cargo build --release --features serial` en EH3D-SERVER. Instale `target/release/eh3d-server` en lugar del programa del paquete. Esto no se ha probado en una CM5.

## Si algo falla

| Lo que ve | Qué mirar |
|---|---|
| ``version `GLIBC_2.39' not found`` | el equipo tiene una glibc anterior: sección 11 |
| `status=226/NAMESPACE` | falta una de las tres carpetas de la sección 4 |
| otros equipos no reciben respuesta | `listen` sigue en `127.0.0.1:18200`: sección 7 |
| `403 https_required` | HTTP sin cifrar desde una dirección fuera de una red privada: use HTTPS |
| cualquier otra cosa | `journalctl -u eh3d-server` dice por qué se paró el servicio |
