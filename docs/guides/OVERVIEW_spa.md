# Visión general: qué programa hace qué y cómo se conectan

[English](OVERVIEW.md) · [Español](OVERVIEW_spa.md) · [Deutsch](OVERVIEW_deu.md) · [Français](OVERVIEW_fra.md) · [Italiano](OVERVIEW_ita.md) · [日本語](OVERVIEW_jpn.md) · [中文](OVERVIEW_zho.md) · [Português](OVERVIEW_por.md)

*Traducción sin revisión de un hablante nativo.*

EH3D es un conjunto de programas separados para un taller pequeño. Cada uno sirve por sí solo; se intercambian **archivos**, y los programas que mueven máquinas pueden además enviar su trabajo a un único **servidor**. Cada repositorio está en `https://github.com/JuanenRac/<name>`; la lista completa con las releases está en el [mapa de la suite](../SUITE_MAP.md). Nada de esto ha ejecutado un trabajo en una máquina: vea [la primera página de las guías](README_spa.md).

## Según lo que quiera hacer

| Quiere | Programa | Orden o ventana |
|---|---|---|
| dibujar un esquema y una placa | EH3D-PHOENIX-PCB | `phoenix` |
| dibujar una caja o una pieza mecánica | EH3D-PHOENIX-CAD | `eh3d-phoenix-cad` |
| ver archivos Gerber y de taladrado | EH3D-GERBERVIEWER | `eh3d-gerberview` |
| fresar el cobre de una placa (aislamiento) | EH3D-ISOCAM | `eh3d-isocam` |
| taladrar una placa en una Bungard CCD | EH3D-DRILLPRO, o EH3D-BUNGARD-GUI | `drillpro`, `drillpro-plan`, `bungard-gui` |
| fresar el contorno de una placa en una Bungard CCD | EH3D-ROUTEPRO, o EH3D-BUNGARD-GUI | `routepro`, `routepro-plan`, `bungard-gui` |
| cortar una plantilla de pasta de soldadura | EH3D-STENCILCAM | `eh3d-stencilcam` |
| planificar la colocación de componentes | EH3D-PHOENIX-PNP | `phoenix-pnp` |
| imprimir en 3D | EH3D-PHOENIX-3DP | `phoenix-3dp` |
| grabar o cortar con láser | EH3D-PHOENIX-LASER | `phoenix-laser` |
| ejecutar un programa de código G en una CNC | EH3D-PHOENIX-CNC | `phoenix-cnc` |
| corregir Z para una mesa que no es plana | EH3D-AUTOLEVEL | `eh3d-autolevel` |
| revisar un programa de código G antes de ejecutarlo | EH3D-CAM-DEBUGGER | `eh3d-camdebug` |
| encontrar marcas fiduciales en una imagen | EH3D-VISION-STUDIO | `eh3d-vision` |
| llevar una lista de herramientas y su desgaste | EH3D-TOOL-MANAGER | `eh3d-tools` |
| arrancar los programas desde un solo sitio | EH3D-SUITE-LAUNCHER | `eh3d-launcher` |

Los repositorios que rodean la herramienta de diseño (el verificador, la simulación térmica, los perfiles de fabricación, el historial de diseño, el pasaporte de proyecto, la base de datos de componentes, el puente de laboratorio, el explorador de diseños y el laboratorio de validación) son bibliotecas tempranas con línea de órdenes, probadas solo con datos creados por sus propias pruebas. EH3D-HYDRA-BRIDGE está planificado: tiene una propuesta de contrato con sus identidades y todavía ningún adaptador.

Las herramientas de planificación `drillpro-plan` y `routepro-plan` se compilan desde el código fuente; los paquetes de las releases llevan los programas con sus pantallas.

## Cómo se conectan las piezas

```text
 design                  CAM and checks                       machine
 ------                  --------------                       -------
 PHOENIX-PCB --Gerber--> ISOCAM, STENCILCAM, GERBERVIEWER
             --drill---> ISOCAM drills -> DRILLPRO ---------.
             --outline-> ISOCAM route  -> ROUTEPRO ---------+--> Bungard CCD (RS-232, USB, or NODE-BUNGARD)
             --positions-> PHOENIX-PNP                       |
 PHOENIX-CAD --STL-----> PHOENIX-3DP --G-code--> printer     |
             --DXF, SVG-> PHOENIX-LASER, PHOENIX-CNC         |
                                                             |
 DRILLPRO, ROUTEPRO, PHOENIX-CNC, PHOENIX-LASER, ... ---> EH3D-SERVER ---> nodes, GRBL controller, simulator
                                                             ^
                  STUDIO (web), ANDROID and IOS apps, touch screens
```

Las flechas muestran qué archivo o mensaje produce un programa para otro. No son una cadena probada: ningún diseño la ha recorrido entera, y la lectura de un archivo hecho por otro programa de la suite hay que comprobarla siempre (ábralo, cuente los taladros, mire el contorno).

## Las tres formas de compartir trabajo entre programas

1. **Archivos sueltos**: Gerber, Excellon, HP-GL, DXF, SVG, STL, código G, CSV.
2. **El proyecto `.eh3d`**: un solo archivo con una rama para cada programa; cada programa escribe solo su rama y avisa cuando lo que hizo está desfasado ([PROJECT_FILE.md](../PROJECT_FILE.md)).
3. **El servidor**: los programas envían trabajos o guardan resultados en EH3D-SERVER, que otros clientes leen después ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_spa.md)). Todos los programas funcionan sin él.

## Quién puede llegar a una máquina

A una máquina llega un programa directamente (puerto serie o nodo, indicado en su archivo de máquina) o el servidor. El panel web, las aplicaciones de teléfono y las pantallas táctiles solo hablan con el servidor. Sin ninguna configuración, DRILLPRO, ROUTEPRO y BUNGARD-GUI funcionan sobre un **simulador** y no mueven nada.
