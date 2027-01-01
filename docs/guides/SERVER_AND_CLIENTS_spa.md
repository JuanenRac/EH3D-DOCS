# El servidor y sus clientes

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*Traducción sin revisión de un hablante nativo.*

EH3D-SERVER guarda usuarios, máquinas y trabajos, ejecuta los trabajos en las máquinas y cuenta a cada cliente cómo van. Es opcional. **Se ha probado contra un simulador; no se ha ejecutado ninguna máquina a través de él y no se ha instalado en una CM5 real tal como describen estas páginas.** Los documentos de referencia están en ese repositorio: `docs/DEPLOY.md` (instalación), `docs/API.md` (comportamiento), `docs/openapi.yaml` (rutas) y `docs/AUTH.md` (inicios de sesión).

## 1. Arránquelo

Coja el paquete de su sistema ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_spa.md)) o compílelo junto a EH3D-DRILLPRO y EH3D-ROUTEPRO con `cargo build --release`. Copie `server.cfg.example` a `server.cfg` y arranque `eh3d-server`. Por defecto escucha en `127.0.0.1:18200`: **solo este ordenador puede llegar a él**. `eh3d-server --check` verifica los ajustes sin arrancar.

Para instalarlo como servicio en una Raspberry Pi CM5 desde una release, siga [el servidor en una CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_spa.md).

## 2. Cree el administrador

Mientras el servidor no tiene ningún usuario, imprime un código de configuración en su consola.

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

El panel web (más abajo) hace lo mismo desde un formulario. Roles: un **viewer** lee; un **operator** además prepara, arranca y confirma trabajos (parar una máquina está abierto a cualquier sesión, paso 5); un **administrator** además gestiona usuarios, tokens y máquinas.

## 3. Añada una máquina

Una máquina dice cómo llegar a ella, con `connection.kind`:

| Tipo | Qué es | Trabajos |
|---|---|---|
| `demo` | un simulador | taladrado, fresado de contorno, código G |
| `node` | una Bungard CCD a través de EH3D-NODE-BUNGARD (dirección y token del nodo) | taladrado, fresado de contorno |
| `grbl` | un controlador GRBL en un puerto serie del ordenador del servidor; necesita un servidor compilado con `--features serial` (los paquetes de las releases lo llevan) | código G |

Empiece con `demo`. Un trabajo se guarda primero como **ready** (preparado); nunca arranca solo. Cuando espera una respuesta (un cambio de herramienta, una confirmación antes de encender el husillo o el láser) alguien la contesta.

## 4. El panel web (EH3D-STUDIO)

Descomprima el paquete de Studio en una carpeta, ponga `studio_dir` en `server.cfg` apuntando a esa carpeta y reinicie. Abra la dirección del servidor en un navegador (`http://127.0.0.1:18200/`).

## 5. Puestos: quién puede arrancar una máquina

Con `auth_start_needs_station` activado (por defecto), solo una sesión iniciada en un **puesto registrado** arranca, confirma, reanuda o autoriza un trabajo de una máquina que se mueve; cualquier otra sesión se trata como un teléfono. Un administrador registra un puesto en la tarjeta Stations de la página Security de Studio (o con `POST /api/v1/auth/stations`); su clave, que empieza por `eh3dst_`, se muestra una sola vez. **Cualquier sesión puede parar una máquina**, sea cual sea su rol o su puesto. Las apps del móvil también ofrecen la parada a cualquier sesión: el botón que para todas las máquinas y la parada de una máquina o de su trabajo. La única excepción es una máquina de un complemento sin ruta de parada propia, cuyo trabajo solo puede cancelar un operador; la app envía entonces al visor a la parada de todas las máquinas.

## 6. Programas del ordenador

Cree un token para cada programa (`POST /api/v1/tokens`; se muestra una vez; dura 90 días salvo que diga otra cosa). Un programa que arranca trabajos de máquina necesita el permiso `jobs:start` indicado por su nombre.

En DRILLPRO, ROUTEPRO y BUNGARD-GUI escriba en el archivo de máquina:

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

Los demás programas (ISOCAM, STENCILCAM, AUTOLEVEL, CAM-DEBUGGER, los programas PHOENIX) tienen sus propios ajustes `server_address`, `server_token` y `server_machine`, sobre todo para guardar resultados en el servidor o enviar trabajos. Sus README listan los ajustes.

## 7. Teléfonos y pantallas táctiles

* **EH3D-ANDROID-CONTROL**: escriba la dirección del servidor y el puerto 18200 e inicie sesión. Muestra las máquinas y los trabajos, detiene un trabajo (pregunta dos veces), prepara trabajos y contesta preguntas. Una versión temprana se instaló y se probó en un teléfono; ninguna versión se ha probado contra un servidor real.
* **EH3D-IOS-CONTROL**: las mismas reglas, portadas; la aplicación no se ha compilado ni ejecutado.
* **EH3D-NODE-BUNGARD-HMI y EH3D-NODE-HMI-GUI**: pantallas táctiles que son clientes del servidor; su firmware no se ha ejecutado en un módulo.

Por defecto los teléfonos no pueden arrancar una máquina (paso 5).

## 8. Acceder desde otros ordenadores

Ponga `listen = 0.0.0.0:18200` o active `network_open`, después de crear el administrador desde el propio ordenador del servidor. El servidor no hace HTTPS por sí mismo: ponga un proxy delante (`docs/DEPLOY.md` de EH3D-SERVER, sección HTTPS) y manténgalo dentro de su propia red o de una VPN. Sin HTTPS, las contraseñas viajan en claro. No lo abra a internet.

## 9. Cosas opcionales, todas apagadas por defecto

Vigilar impresoras 3D solo en lectura (`printers_enabled`), los nodos de colocación de componentes (`pnp_nodes_enabled`), actualizaciones desde Studio (`updates_dir`), anunciar el servidor en la red (`mdns_announce`). `server.cfg.example` describe cada clave, y Studio las dibuja con su riesgo. Haga copia de seguridad de `data_dir`: es toda la memoria del servidor.
