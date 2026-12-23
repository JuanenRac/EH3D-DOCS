# Dónde están los ajustes

[English](SETTINGS_FILES.md) · [Español](SETTINGS_FILES_spa.md) · [Deutsch](SETTINGS_FILES_deu.md) · [Français](SETTINGS_FILES_fra.md) · [Italiano](SETTINGS_FILES_ita.md) · [日本語](SETTINGS_FILES_jpn.md) · [中文](SETTINGS_FILES_zho.md) · [Português](SETTINGS_FILES_por.md)

*Traducción sin revisión de un hablante nativo.*

La mayoría de los ficheros son líneas simples `key = value`, con `#` al principio de un comentario. En la mayoría de los programas una clave desconocida o un valor fuera de rango es un error que nombra la línea; las pantallas de los nodos, en cambio, mantienen el valor seguro por defecto y dicen qué línea no pudieron usar. Una opción de la línea de órdenes suele imponerse al fichero.

| Programa | Fichero o lugar | Cómo ver todas las claves |
|---|---|---|
| EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (cómo se llega a la máquina, velocidades, rampas) | el fichero de máquina: `%APPDATA%\EH3D\machine.cfg` (Windows), `~/.config/eh3d/machine.cfg` (Linux, macOS), o `--connection FILE`. Sin el fichero por defecto el trabajo se ejecuta en el simulador | `machine.cfg.example` en el paquete; `docs/CONNECTION.md` de EH3D-DRILLPRO |
| Configuración clásica y tablas de herramientas | `DRILLPRO.DCF`, `DRILLPRO.DTD`, `ROUTEPRO.RCF`, `ROUTEPRO.RTD` en la carpeta `--data` | los ficheros del paquete |
| Formato de números elegido para los ficheros de taladrado | `DRILLPRO.FMT` en la carpeta de datos | `--drill-format` |
| EH3D-ISOCAM | `--config FILE` | `eh3d-isocam config` |
| EH3D-STENCILCAM | `--config FILE` (`stencil.cfg`) | `eh3d-stencilcam config` |
| EH3D-AUTOLEVEL | `--config FILE` | `eh3d-autolevel config` |
| EH3D-GERBERVIEWER | `--config FILE` | `examples/gerberview.cfg` |
| EH3D-PHOENIX-LASER | `--config FILE` | `phoenix-laser settings`, `docs/vector-settings.md` |
| EH3D-PHOENIX-3DP | `--config FILE`; los perfiles de impresora son ficheros del mismo tipo | `examples/phoenix-3dp.cfg` |
| EH3D-PHOENIX-PNP | `--config FILE` | `examples/machine.cfg`, `phoenix-pnp config-check FILE` |
| EH3D-PHOENIX-PCB | ficheros en `config/` (reglas, perfiles de exportación y otros) | la página de `docs/` de cada función |
| EH3D-TOOL-MANAGER, EH3D-SUITE-LAUNCHER | `tools.cfg`, `launcher.cfg` | el fichero `.example` del paquete |
| EH3D-SERVER | `server.cfg` a su lado, o `--config FILE`; los cambios hechos en la página Security se guardan en `policy.json` de la carpeta de datos y se imponen al fichero | `server.cfg.example`, `docs/settings-contract.json` |
| EH3D-STUDIO | sin fichero: idioma, tema y refresco se guardan en el navegador | sus Preferences |
| EH3D-UPDATER | `~/.eh3d_updater_settings.json` | el README de EH3D-UPDATER |
| Nodos | un documento en la flash, editado en el panel web del nodo | el README del nodo |
| Pantallas táctiles | `hmi.cfg` en la partición `config` del módulo | `hmi.cfg.example` |
| Aplicaciones de teléfono | dentro de la aplicación: dirección del servidor e inicio de sesión | - |

EH3D-CAM-DEBUGGER no tiene fichero de ajustes propio aparte del del enlace con el servidor; sus límites son opciones de la línea de órdenes.

## Claves del enlace con el servidor

Los programas que hablan con el servidor usan `server_address` (`host:port`; vacío significa desactivado), `server_token` y `server_machine`, en su propio fichero de ajustes o en el fichero de máquina. **Un fichero que contiene un token es un secreto**: no lo comparta ni lo adjunte a un informe.
