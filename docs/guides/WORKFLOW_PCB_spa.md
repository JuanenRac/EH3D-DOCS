# De una placa a los ficheros de máquina

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*Traducción sin revisión de un hablante nativo.*

Los pasos siguientes encadenan los programas de la suite. Cada orden sale de la documentación del propio programa, pero **la cadena completa nunca se ha ejecutado de principio a fin, nada hecho así se ha fresado, taladrado, cortado ni montado, y ninguna otra herramienta ha abierto los ficheros Gerber y de taladrado de PHOENIX-PCB.** Revise cada fichero antes del paso siguiente. Sustituya los nombres en mayúsculas por los suyos.

Un ejemplo resuelto con una placa pequeña está en el [tutorial de una PCB a los programas Bungard](../tutorials/TUTORIAL_PCB_TO_BUNGARD_spa.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. La placa

EH3D-PHOENIX-PCB (`phoenix`) tiene su propio editor, lee diseños de EAGLE y KiCad (lectores prototipo) y revisa una placa. Sus tutoriales, en los ocho idiomas, están en `docs/tutorials/` de ese repositorio; empiece por [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). Las placas de otra herramienta de diseño pueden pasar al paso 3 con los ficheros Gerber y Excellon que esa herramienta escriba.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` escribe un fichero Gerber X2 por cada capa (`NN_<layer>.gbr`), `drill_pth.drl` y `drill_npth.drl`, `placement.csv`, `bom.csv` y `manifest.json` con el SHA-256 de cada fichero. Vuelve a leer los ficheros antes de escribirlos y nunca reemplaza un fichero que ya existe. Detalles: `docs/EXPORT.md` de ese repositorio.

## 2. Mire antes de cortar

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Mire la imagen: tamaño en milímetros, taladros dentro del cobre, capas unas sobre otras, caras en espejo.

## 3. Aislamiento del cobre (EH3D-ISOCAM)

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2
eh3d-isocam simulate iso.nc
```

La salida es código G para `.nc`, HP-GL para `.plt` y DXF para `.dxf`. Los diámetros de herramienta, la profundidad, el avance y el espejado de la cara inferior son ajustes: `eh3d-isocam config` muestra cada uno con su valor por defecto, y `--config FILE` o una opción del mismo nombre lo cambia. ISOCAM no limpia el cobre entre los recorridos salvo que se lo pida (`rubout-area`).

## 4. Taladrado (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd
drillpro-plan holes.ncd
```

`drillpro-plan` (como `routepro-plan` más abajo) no está en los paquetes de las releases: ejecútelo desde una copia del código fuente con `cargo run --release --bin drillpro-plan -- holes.ncd`. Calcula el trabajo sobre el papel con los mismos taladros, herramientas y fichero de máquina que usa un arranque (`--data DIR` es la carpeta con la tabla de herramientas y la configuración), e indica hasta dónde llega cada eje. Un fichero de taladrado que no dice cómo están escritos sus números se rechaza hasta que usted elija (`--drill-format`). Compare el número de taladros y el tamaño del recuadro con la placa. Después abra el fichero en `drillpro`; sin fichero de máquina se ejecuta en el simulador.

## 5. Fresado del contorno (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt
routepro-plan outline.plt
```

ROUTEPRO lee HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR`; las demás órdenes se cuentan y se ignoran). La profundidad, las pasadas y los avances de cada pluma están en su tabla de herramientas. La compensación del radio de la fresa se fija con `cutter_mm` en el fichero de máquina, para que los recorridos no se desplacen dos veces. EH3D-BUNGARD-GUI abre ficheros de taladrado y HP-GL, y contornos Gerber y DXF, y ejecuta los dos tipos de trabajo.

## 6. Una mesa que no es plana

`eh3d-autolevel apply MAP.txt iso.nc iso-level.nc` corrige Z con un mapa de alturas y rechaza los arcos salvo que se indique `--arcs cut`. Los mapas hechos hasta ahora vienen de una sonda simulada (`eh3d-autolevel demo-map`); no se ha medido ninguna mesa real.

## 7. Plantilla de pasta de soldadura (EH3D-STENCILCAM)

```bash
eh3d-stencilcam check PASTE.gbr --material steel --thickness 0.1
eh3d-stencilcam convert PASTE.gbr stencil.nc --material steel --thickness 0.1
```

`check` informa de las aberturas que no soltarían la pasta. La salida es código G para un láser o HP-GL para un plóter. El ancho de corte (kerf) de su láser hay que medirlo e indicarlo (`--kerf`). No se ha cortado ninguna plantilla.

## 8. Colocación de los componentes (EH3D-PHOENIX-PNP)

```bash
phoenix-pnp parts POSITIONS.csv
phoenix-pnp check POSITIONS.csv FEEDERS.csv
phoenix-pnp preflight POSITIONS.csv FEEDERS.csv
phoenix-pnp simulate POSITIONS.csv FEEDERS.csv
```

Lee ficheros de posiciones de KiCad y tablas CSV; ejecute primero `parts` y compruebe que ha entendido el suyo, incluida la rotación de los componentes de la cara inferior. La tabla de alimentadores la escribe usted (el repositorio tiene ejemplos). Todo se ejecuta en una máquina simulada: el programa no mueve ninguna máquina y no tiene cámara.

## El mismo trabajo dentro de un proyecto

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` y `eh3d-stencilcam project convert FILE.eh3d` trabajan sobre el encargo que hay dentro de un proyecto `.eh3d`, guardan sus resultados en su propia rama y avisan cuando el encargo ha cambiado desde entonces ([PROJECT_FILE.md](../PROJECT_FILE.md)).
