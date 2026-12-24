# Impresión 3D, láser y CNC

[English](WORKFLOW_PRINT_LASER_CNC.md) · [Español](WORKFLOW_PRINT_LASER_CNC_spa.md) · [Deutsch](WORKFLOW_PRINT_LASER_CNC_deu.md) · [Français](WORKFLOW_PRINT_LASER_CNC_fra.md) · [Italiano](WORKFLOW_PRINT_LASER_CNC_ita.md) · [日本語](WORKFLOW_PRINT_LASER_CNC_jpn.md) · [中文](WORKFLOW_PRINT_LASER_CNC_zho.md) · [Português](WORKFLOW_PRINT_LASER_CNC_por.md)

*Traducción sin revisión de un hablante nativo.*

**Nada de esta página se ha ejecutado en una impresora, un láser o una CNC de verdad, y una persona ha visto en pantalla las ventanas de los programas PHOENIX, funcionando bien, sin revisarlas punto por punto.** Un archivo que pasa una comprobación del programa no es un archivo seguro para su máquina.

Ejemplos resueltos: [de una pieza CAD a un archivo de impresión 3D](../tutorials/TUTORIAL_CAD_TO_3DP_spa.md) y [una placa en el láser y en la CNC](../tutorials/TUTORIAL_LASER_AND_CNC_spa.md).

## Impresión 3D (EH3D-PHOENIX-3DP, `phoenix-3dp`)

Lee STL, OBJ y 3MF, lamina con un pequeño laminador propio y escribe código G para los dialectos Marlin, Klipper, RepRapFirmware y Bambu. Los perfiles de impresora proceden de datos públicos y ninguno se ha probado en una impresora.

```bash
phoenix-3dp printers --search NAME
phoenix-3dp info MODEL.stl --printer ID
phoenix-3dp fit MODEL.stl --printer ID
phoenix-3dp slice MODEL.stl --printer ID --report --out part.gcode
phoenix-3dp check-profile ID --gcode part.gcode
```

Una temperatura o una velocidad por encima de lo que permite el perfil se rechaza, no se recorta. `--process draft|standard|fine|strong` elige un proceso de partida y `--set "key=value;key=value"` cambia ajustes. Los enlaces con impresoras (Moonraker, OctoPrint, Bambu) solo se han probado contra simuladores, y el enlace directo con una impresora Bambu tiene todas las órdenes apagadas por defecto. El servidor también puede vigilar impresoras **solo en lectura** ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_spa.md)).

## Láser (EH3D-PHOENIX-LASER, `phoenix-laser`)

Graba imágenes y corta o rellena dibujos SVG, DXF y LBRN2.

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
phoenix-laser engrave IMAGE.png photo.nc --width-mm 50 --dot-mm 0.1
phoenix-laser layers DRAWING.svg --config FILE
phoenix-laser cut DRAWING.svg part.nc --config FILE
phoenix-laser verify part.nc --bed 300,200
phoenix-laser frame frame.nc --gcode part.nc
phoenix-laser checklist
```

Fije la potencia, la velocidad, las pasadas y el ancho del haz de cada capa en el archivo de ajustes (`docs/vector-settings.md` de ese repositorio); `verify` compara el programa con los límites que usted le dé. Haga primero la rejilla de calibración en un retal. Un láser necesita un cerramiento, las gafas adecuadas, una ventilación apropiada para el material y una persona vigilando; algunos materiales desprenden humos tóxicos y no deben cortarse. Ningún software de la suite sabe qué hay bajo el haz.

## CNC (EH3D-PHOENIX-CNC, `phoenix-cnc`)

La ventana mueve por defecto una máquina **simulada**: posición, avance manual, cero, búsqueda de origen, un programa de código G con pausa y parada y su recorrido dibujado sobre la mesa.

```bash
phoenix-cnc --report PROGRAM.nc
phoenix-cnc --ports
phoenix-cnc --grbl PORT
```

La máquina simulada solo acepta movimientos rectos: los arcos, los ciclos fijos y el palpado se comprueban y se cronometran sobre el papel, y un programa que los lleve se detiene en esa línea en el simulador. Un puerto serie se abre solo para GRBL, grblHAL o Marlin; los tres se han probado únicamente contra simuladores. La parada de emergencia de la ventana no es un circuito de seguridad.

### Revise antes un programa (EH3D-CAM-DEBUGGER)

```bash
eh3d-camdebug check PROGRAM.nc --table 100,80 --clamp 20,-5,30,5,6
```

Informa del tiempo (una cota superior), de los movimientos rápidos dentro del material, de los movimientos fuera de la mesa, de los cortes con el husillo parado y del cabezal sobre las mordazas. Termina con 1 ante una alerta y con 3 cuando solo hay avisos.

## De dónde salen los dibujos

EH3D-PHOENIX-CAD (`eh3d-phoenix-cad export PROJECT --format stl|3mf|step|dxf|svg|...`) hace cajas y piezas; ningún otro programa CAD ha abierto sus archivos y nada se ha impreso ni mecanizado a partir de ellos. Vea `docs/EXPORT.md` de ese repositorio.
