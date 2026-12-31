# De una placa a los archivos de máquina

[English](WORKFLOW_PCB.md) · [Español](WORKFLOW_PCB_spa.md) · [Deutsch](WORKFLOW_PCB_deu.md) · [Français](WORKFLOW_PCB_fra.md) · [Italiano](WORKFLOW_PCB_ita.md) · [日本語](WORKFLOW_PCB_jpn.md) · [中文](WORKFLOW_PCB_zho.md) · [Português](WORKFLOW_PCB_por.md)

*Traducción sin revisión de un hablante nativo.*

Los pasos siguientes encadenan los programas de la suite. Cada orden sale de la documentación del propio programa, pero **la cadena completa nunca se ha ejecutado de principio a fin, nada hecho así se ha fresado, taladrado, cortado ni montado, y ninguna otra herramienta ha abierto los archivos Gerber y de taladrado de PHOENIX-PCB.** Revise cada archivo antes del paso siguiente. Sustituya los nombres en mayúsculas por los suyos.

Un ejemplo resuelto con una placa pequeña está en el [tutorial de una PCB a los programas Bungard](../tutorials/TUTORIAL_PCB_TO_BUNGARD_spa.md).

```text
board -> checks -> Gerber + drill + positions -> isolation / drills / outline / stencil / placement
```

## 1. La placa

EH3D-PHOENIX-PCB (`phoenix`) tiene su propio editor, lee diseños de EAGLE y KiCad (lectores prototipo) y revisa una placa. Sus tutoriales, en los ocho idiomas, están en `docs/tutorials/` de ese repositorio; empiece por [From a board to the fabrication files](https://github.com/JuanenRac/EH3D-PHOENIX-PCB/blob/main/docs/tutorials/TUTORIAL_BOARD_TO_FABRICATION.md). Las placas de otra herramienta de diseño pueden pasar al paso 3 con los archivos Gerber y Excellon que esa herramienta escriba.

```bash
phoenix check --rules RULES.json BOARD
phoenix export --out fab BOARD
```

`export` escribe un archivo Gerber X2 por cada capa (`NN_<layer>.gbr`), `drill_pth.drl` y `drill_npth.drl`, `placement.csv`, `bom.csv` y `manifest.json` con el SHA-256 de cada archivo. Vuelve a leer los archivos antes de escribirlos y nunca reemplaza un archivo que ya existe. Detalles: `docs/EXPORT.md` de ese repositorio.

## 2. Mire antes de cortar

```bash
eh3d-gerberview check COPPER.gbr DRILL.drl
eh3d-gerberview render view.svg COPPER.gbr DRILL.drl OUTLINE.gbr
```

Mire la imagen: tamaño en milímetros, taladros dentro del cobre, capas unas sobre otras, caras en espejo.

## 3. Aislamiento del cobre (EH3D-ISOCAM)

**Un solo origen para todos los archivos.** ISOCAM mueve un plot (`.plt`) para que no quede ninguna coordenada negativa y deja el archivo de taladrado donde está, y una placa de KiCad suele tener la Y negativa: el contorno se cortaría desplazado respecto de los taladros. Dé los mismos `--offset-x-mm` y `--offset-y-mm` a `isolate`, `drills` (paso 4) y `route` (paso 5), lo bastante grandes para que todas las coordenadas sean positivas, y añada `--hpgl-shift-negative no` a cada plot. El [tutorial](../tutorials/TUTORIAL_PCB_TO_BUNGARD_spa.md) calcula los números para su placa.

```bash
eh3d-isocam check COPPER.gbr
eh3d-isocam isolate COPPER.gbr iso.nc --passes 2 --offset-x-mm X_MM --offset-y-mm Y_MM
eh3d-isocam simulate iso.nc
```

La salida es código G para `.nc`, HP-GL para `.plt` y DXF para `.dxf`. Los diámetros de herramienta, la profundidad, el avance y el espejado de la cara inferior son ajustes: `eh3d-isocam config` muestra cada uno con su valor por defecto, y `--config FILE` o una opción del mismo nombre lo cambia. ISOCAM no limpia el cobre entre los recorridos salvo que se lo pida (`rubout-area`).

## 4. Taladrado (EH3D-DRILLPRO, Bungard CCD)

```bash
eh3d-isocam drills drill_pth.drl holes.ncd --offset-x-mm X_MM --offset-y-mm Y_MM
drillpro-plan holes.ncd
```

`drillpro-plan` (como `routepro-plan` más abajo) no está en los paquetes de las releases: ejecútelo desde una copia del código fuente con `cargo run --release --bin drillpro-plan -- holes.ncd`. Calcula el trabajo sobre el papel con los mismos taladros, herramientas y archivo de máquina que usa un arranque (`--data DIR` es la carpeta con la tabla de herramientas y la configuración), e indica hasta dónde llega cada eje. Un archivo de taladrado que no dice cómo están escritos sus números se rechaza hasta que usted elija (`--drill-format`). Compare el número de taladros y el tamaño del recuadro con la placa. Después abra el archivo en `drillpro`; sin archivo de máquina se ejecuta en el simulador.

## 5. Fresado del contorno (EH3D-ROUTEPRO)

```bash
eh3d-isocam route OUTLINE.gbr outline.plt --offset-x-mm X_MM --offset-y-mm Y_MM --hpgl-shift-negative no
routepro-plan outline.plt
```

ROUTEPRO lee HP-GL (`IN`, `SP`, `PU`, `PD`, `PA`, `PR`; las demás órdenes se cuentan y se ignoran). La profundidad, las pasadas y los avances de cada pluma están en su tabla de herramientas. `eh3d-isocam route` ya ha desplazado el contorno hacia fuera el radio de la fresa (`route_tool_mm`, 1 mm por defecto), así que con su plot no ponga `cutter_mm` en el archivo de máquina: ROUTEPRO desplazaría el recorrido por segunda vez y la placa saldría más grande. `cutter_mm` es solo para un contorno dibujado a su medida real. EH3D-BUNGARD-GUI abre archivos de taladrado y HP-GL, y contornos Gerber y DXF, y ejecuta los dos tipos de trabajo.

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

Lee archivos de posiciones de KiCad y tablas CSV; ejecute primero `parts` y compruebe que ha entendido el suyo, incluida la rotación de los componentes de la cara inferior. La tabla de alimentadores la escribe usted (el repositorio tiene ejemplos). Todo se ejecuta en una máquina simulada: el programa no mueve ninguna máquina y no tiene cámara.

## El mismo trabajo dentro de un proyecto

`eh3d-isocam project isolate FILE.eh3d`, `drillpro-plan project plan FILE.eh3d`, `routepro-plan project ...` y `eh3d-stencilcam project convert FILE.eh3d` trabajan sobre el encargo que hay dentro de un proyecto `.eh3d`, guardan sus resultados en su propia rama y avisan cuando el encargo ha cambiado desde entonces ([PROJECT_FILE.md](../PROJECT_FILE.md)).
