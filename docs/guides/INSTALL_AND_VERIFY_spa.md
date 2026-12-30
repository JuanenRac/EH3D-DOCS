# Instalar una release y comprobar la descarga

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*Traducción sin revisión de un hablante nativo.*

## Qué contiene una release

| Archivo | Qué es |
|---|---|
| el paquete | un programa (`.zip` para Windows, `.tar.gz` para Linux y macOS), una imagen de firmware (`.bin`), la aplicación Android (`.apk`), las páginas de Studio o un archivo del código fuente |
| `<package>.sha256` | el SHA-256 de ese paquete: muestra que el archivo llegó entero |
| `<package>.sig` | una firma OpenSSH de ese paquete: muestra quién lo hizo (la aplicación Android no tiene una propia, la firma el registro) |
| `eh3d-release.json` | el registro: el repositorio, la versión y cada archivo con su arquitectura, tamaño y SHA-256 |
| `eh3d-release.json.sig` | la firma del registro |
| `SHA256SUMS` | en muchas releases, no en todas: el SHA-256 de los demás archivos de la release en una sola lista |

Cada paquete tiene su propio `.sha256`, y el registro los lista todos. `SHA256SUMS` no está firmado: como un `.sha256`, solo muestra que un archivo llegó entero, así que no sustituye a la comprobación de las firmas de más abajo. Las releases publicadas antes de que existiera el registro solo tienen el `.sha256` y el `.sig` de cada archivo.

## Qué paquete

| Tiene | Coja el archivo que termina en |
|---|---|
| Windows de 64 bits (32 bits) | `windows-x86_64.zip` (`windows-x86.zip`) |
| Linux en un PC | `linux-x86_64.tar.gz` |
| Linux en una CM5 u otro ARM de 64 bits | `linux-aarch64.tar.gz` (publicado para el servidor) |
| macOS en Apple silicon (Intel) | `macos-arm64.tar.gz` (`macos-x86_64.tar.gz`) |
| un nodo o una pantalla táctil | `-complete.bin` para el primer grabado por cable, `-app.bin` para actualizar desde el panel del nodo; el nombre dice también qué placa (`s3-eth`, `s3-wifi`, `p4`) |

No todos los repositorios publican todos los sistemas. DRILLPRO y ROUTEPRO publican además paquetes `console` que funcionan en un terminal.

## Compruébelo

1. Ponga el paquete y los otros cuatro archivos en una carpeta.
2. Guarde la clave pública de las releases en un archivo llamado `allowed_signers`. La línea que hay que guardar, y su huella, están en [RELEASE_KEY.md](../RELEASE_KEY.md). Tómela de este repositorio, no de la carpeta descargada.
3. La forma fácil, con Python y `ssh-keygen`, desde una copia de este repositorio:

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS` (código de salida 0) significa que cada archivo de la carpeta está respaldado: coincide con su `.sha256`, su `.sig` es una firma válida de la clave y concuerda con el registro firmado. Un archivo que nada respalda (añadido a la carpeta, o una carpeta dentro de ella) se nombra y hace fallar la comprobación. Un archivo que el registro nombra y que no está en la carpeta solo da un aviso (`WARNING`) con `--dir`, y hace fallar con `--repo` y `--all`. El código de salida 1 significa que algo está mal y cada línea dice qué; 2 es un uso incorrecto.

4. A mano, en Linux o macOS:

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

En Windows PowerShell, que no tiene la redirección `<`:

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

La respuesta debe ser `Good "eh3d-release" signature`. Después abra `eh3d-release.json` y compruebe que nombra el repositorio y la versión que quería, y su archivo con su SHA-256. Si algo no coincide, no ejecute el archivo.

La firma la comprueba usted, no el sistema operativo: no es un certificado de firma de código de Windows ni de macOS.

## Instale

Un programa de escritorio no necesita instalador: descomprima el archivo en una carpeta propia y ejecute el programa de dentro. Mantenga juntos los archivos de la carpeta (algunos paquetes llevan junto al programa una biblioteca para archivos PDF, ejemplos de configuración o guías).

* **Servidor y panel web**: [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_spa.md) y `docs/DEPLOY.md` de EH3D-SERVER.
* **Aplicación Android**: compruebe la carpeta como arriba y después instale el `.apk` permitiendo la instalación desde ese origen. Una actualización solo se instala sobre la aplicación anterior cuando ambas están firmadas con la misma clave de Android.
* **Aplicación para iPhone**: no hay paquete que instalar; hay que compilarla en un Mac con Xcode, y nunca se ha compilado ni ejecutado como aplicación completa.
* **Firmware de los nodos**: [NODES_AND_SAFETY.md](NODES_AND_SAFETY_spa.md). Ninguna imagen se ha ejecutado en una placa.

## Actualizaciones

Cómo se actualizan la CM5, un PC de desarrollo y la interfaz moderna está en [UPDATING.md](../UPDATING.md), y el trabajo desde una carpeta de releases sin GitHub en [LOCAL_WORK.md](../LOCAL_WORK.md). Ninguno de ellos ha actualizado todavía una instalación real.
