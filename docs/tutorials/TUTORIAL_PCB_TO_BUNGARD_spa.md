# Tutorial: de una PCB a los programas Bungard

Lleva una placa pequeña (30 mm por 20 mm, dos resistencias, una vía) desde el archivo de diseño hasta los archivos que cargan EH3D-DRILLPRO y EH3D-ROUTEPRO: taladros, trayectorias de aislamiento y contorno.

*Traducción sin revisión de un hablante nativo.*

**Qué se ha comprobado:** todas las órdenes de abajo se ejecutaron con los paquetes publicados para Windows (PHOENIX-PCB 0.3.0, GERBERVIEWER 0.1.6, ISOCAM 0.2.7, DRILLPRO 0.3.1, ROUTEPRO 0.2.8), y los tres archivos se cargaron en los dos programas Bungard sin máquina. **No se ha taladrado, fresado ni cortado nada.** Ningún trabajo completo de la suite se ha hecho en una máquina Bungard.

## Antes de empezar

* Descargue los paquetes y compruébelos: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_spa.md) (en inglés). Ejecute cada programa desde la carpeta donde lo descomprimió o dé la ruta completa. En Windows PowerShell un programa de la carpeta actual se escribe `.\nombre`.
* La placa de ejemplo es `examples/tutorials/kicad/demo.kicad_pcb` del repositorio EH3D-PHOENIX-PCB, con el archivo de reglas `examples/tutorials/rules_relaxed.json`. No van dentro del paquete publicado: cójalos del repositorio. Las órdenes suponen que están en la carpeta de trabajo.

## 1. Comprobar la placa y escribir los archivos de fabricación

```bash
phoenix check --rules rules_relaxed.json demo.kicad_pcb
phoenix export --out fab demo.kicad_pcb
```

`check` muestra `Confirmed: 0` e `Inconclusive: 0`. `export` escribe diez archivos en la carpeta nueva `fab`, entre ellos `02_f_cu.gbr` (cobre superior), `06_edge_cuts.gbr` (contorno), `drill_pth.drl` (taladros metalizados) y `manifest.json`.

## 2. Mirar antes de cortar

```bash
eh3d-gerberview info fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
eh3d-gerberview check fab/02_f_cu.gbr fab/drill_pth.drl
eh3d-gerberview render view.svg fab/02_f_cu.gbr fab/drill_pth.drl fab/06_edge_cuts.gbr
```

`check` dice que los taladros están dentro del cobre (con una sola capa de cobre no hay nada que alinear). No incluya el contorno en `check`: compara los centros de las capas, y un cobre que no está en el centro de la placa hace que falle. Abra `view.svg` en un navegador y mire el tamaño, los taladros y las caras en espejo.

## 3. Un solo origen para todos los archivos

La placa exportada tiene coordenadas Y negativas (de 0 hasta -20). Desplace todas las salidas de ISOCAM lo mismo, para que sean positivas y compartan el origen:

```text
--offset-x-mm 5 --offset-y-mm 25
```

La placa queda entonces de X 5 a 35 mm y de Y 5 a 25 mm. Para un trazado (`.plt`) añada además `--hpgl-shift-negative no`. **Sin eso ISOCAM mueve el trazado por su cuenta y ya no coincide con el archivo de taladros.**

## 4. Trayectorias de aislamiento

```bash
eh3d-isocam check fab/02_f_cu.gbr
eh3d-isocam isolate fab/02_f_cu.gbr iso.plt --passes 2 --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`check` responde `the tool fits between every piece of copper`. El resultado es un archivo HP-GL para ROUTEPRO: 8 trayectorias, pluma `SP1` para la primera pasada y `SP2` para la segunda. La herramienta es de 0,2 mm (`fine_tool_mm`); `eh3d-isocam config` lista todos los ajustes con su valor por defecto. Una capa inferior hay que ponerla en espejo (ajuste `mirror`); este ejemplo solo tiene capa superior. Para una máquina de código G escriba `iso.nc` y compruébelo con `eh3d-isocam simulate iso.nc`.

## 5. Taladros y contorno

```bash
eh3d-isocam drills fab/drill_pth.drl holes.ncd --offset-x-mm 5 --offset-y-mm 25
eh3d-isocam route fab/06_edge_cuts.gbr outline.plt --offset-x-mm 5 --offset-y-mm 25 --hpgl-shift-negative no
```

`holes.ncd` tiene 3 taladros: `T1` (0,3 mm, la vía) y `T2` (0,8 mm, dos pads). `outline.plt` es una trayectoria, ya desplazada hacia fuera el radio de una fresa de 1 mm (`route_tool_mm`). Por eso no ponga `cutter_mm` en el archivo de máquina de ROUTEPRO: la trayectoria se desplazaría dos veces.

## 6. Taladrado: EH3D-DRILLPRO

```bash
drillpro holes.ncd --lang es
```

Sin archivo de máquina el trabajo corre en el simulador incorporado. La pantalla principal muestra `Total 00003`, el nombre del archivo, X de 15.01 a 24.99 e Y de 13.00 a 15.01 mm. La letra resaltada de cada rótulo pulsa su botón. Antes de una placa real:

* **Desfase** (dos campos, y el botón **Despl.** para fijarlos moviendo el cabezal): dónde está en la mesa el origen de sus archivos. El paquete trae 2,50 mm.
* **Grosor** (debajo de Z): grosor de la placa. El paquete trae 1,00; escriba 1,60 para una placa normal. **Base** es la placa de sacrificio de debajo.
* **Herram.**: la tabla de herramientas. La línea `01` es el `T1` del archivo y la línea `02` el `T2`; los números no son diámetros. En el paquete las dos líneas tienen **Carrera** (cuánto pasa la punta más allá de la placa) 0.0: ponga la que necesiten sus brocas y revise **Avance** y **Husillo**.
* **Config.**: los límites son el tamaño real de su mesa.
* **Iniciar**: el programa pregunta `¿Arrancar el husillo?` (**¡Atención!**) y después muestra **Cambio de herramienta** para cada herramienta. `Esc` abre **INTERRUMPIDO / ¿Y ahora qué?** con **Cont.** y **Abortar**.

El botón **Cargar** abre otro archivo. `drillpro-console` dibuja las mismas pantallas en un terminal.

## 7. Aislamiento y contorno: EH3D-ROUTEPRO

ROUTEPRO toma la profundidad de cada pluma de su tabla: la pluma `SP1` corta con la línea `01`. **En la tabla del paquete las líneas 01 y 02 cortan 1,8 mm en dos pasadas: con esa tabla el aislamiento serraría la placa.** Haga una carpeta con su propia copia de `ROUTEPRO.RTD` y `ROUTEPRO.RCF` para el aislamiento:

1. Copie los dos archivos a una carpeta nueva `iso-tools`.
2. En `iso-tools/ROUTEPRO.RTD` cambie las líneas `01` y `02` a `0.1 01 0500 0200 60000` (profundidad, pasadas, avance, avance de bajada, husillo) conservando el número del principio de cada línea. Son valores de partida para probar en un retal, no una receta probada.

```bash
routepro iso.plt --data iso-tools --lang es
routepro outline.plt --lang es
```

La primera pantalla muestra `Total 00008` y la segunda `Total 00001` con X de 4.50 a 35.50 e Y de 4.50 a 25.50 mm: la placa ampliada en el radio de la fresa. Ponga **Desfase** y **Grosor** como en DRILLPRO, revise **Herram.** y pulse **Iniciar**. El contorno usa la línea `01` de la tabla normal (1,8 mm, dos pasadas).

Un orden razonable en la máquina es taladros, aislamiento y contorno, sin mover la placa entre medias.

## Antes de una máquina real

Los programas arrancan en simulador. La máquina real se elige en el archivo `machine.cfg` (copie `machine.cfg.example`) y desde entonces **Iniciar mueve la máquina**. Lea el `GUIDE_spa.txt` del paquete y [NODES_AND_SAFETY.md](../guides/NODES_AND_SAFETY_spa.md). Pruebe primero sin herramienta en el husillo y con la mano cerca del interruptor: los programas no son un sistema de seguridad. El protocolo serie ha movido los ejes de una Bungard CCD MTC; no se ha hecho en ella ningún trabajo de taladrado ni de fresado.
