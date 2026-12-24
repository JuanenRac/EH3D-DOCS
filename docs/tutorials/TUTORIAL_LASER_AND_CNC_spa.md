# Tutorial: una chapa en el láser y en la CNC

Prepare la misma chapa pequeña (con un agujero y un panel) para un láser con EH3D-PHOENIX-LASER y para una CNC con EH3D-PHOENIX-CNC, comprobando cada programa antes de que nada se mueva.

*Traducción sin revisión de un hablante nativo.*

**Qué se ha comprobado:** todas las órdenes de abajo se ejecutaron con los paquetes publicados para Windows (PHOENIX-LASER 0.2.4, PHOENIX-CNC 0.3.3, CAM-DEBUGGER 0.1.5) sobre archivos y simuladores. **No se ha quemado ni fresado nada y no se ha conectado ningún controlador real**, tampoco para el modo láser `$32=1`.

## Antes de empezar

Descargue los paquetes y compruébelos: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_spa.md) (en inglés). El paquete del láser trae la carpeta `examples` que se usa aquí (`plate.svg`, `plate.dxf`, `plate.cfg`, `safety.cfg`); la parte de CNC usa también su `plate.dxf`. Ejecute las órdenes desde la carpeta que contiene `examples`, con los programas en el `PATH` o escritos con su ruta completa.

Un láser necesita cerramiento, gafas para su longitud de onda, extracción y una persona vigilando. Una CNC necesita sus resguardos, su parada de emergencia y la pieza bien sujeta. Ningún software de la suite es un sistema de seguridad.

## Parte 1: láser

### 1. Modo láser del controlador

Un controlador GRBL tiene que estar en modo láser, `$32=1`, y `$30` tiene que ser la potencia máxima del programa (1000 en `plate.cfg`). Con `$32=0` el haz puede quedarse encendido con el cabezal parado. Guarde en un archivo de texto la respuesta del controlador a `$$` y compruébela (no se envía nada a la máquina):

```bash
phoenix-laser controller settings.txt --config examples/plate.cfg --lang en
```

Con `$32=0` termina con `1` y dice que el modo láser está apagado. Ponga `$32=1` con su propio emisor; `phoenix-laser grbl laser-mode on` solo puede hacerlo en un controlador con puerto de red (`--address HOST:PORT --confirm-write --confirm-dangerous`) y solo se ha probado contra un simulador (`--simulator`).

### 2. Cuadros de prueba en un retal

```bash
phoenix-laser calibrate test.nc --powers 20:80:20 --feeds 1000:3000:1000
```

Escribe 12 cuadros, potencias del 20 al 80 % contra 1000 a 3000 mm/min. Quémelos en un retal de su material y escriba la potencia y la velocidad elegidas en las capas del archivo `.cfg`.

### 3. Hacer el programa

```bash
phoenix-laser layers examples/plate.svg --config examples/plate.cfg
phoenix-laser cut examples/plate.svg plate.nc --config examples/plate.cfg --origin 40,40
phoenix-laser verify plate.nc --config examples/safety.cfg
```

`layers` dice qué hace cada color: aquí el rojo se corta al 90 % y 300 mm/min en dos pasadas y el azul se graba al 25 %. `verify` termina con `verdict: pass`.

Por qué `--origin 40,40`: sin él la compensación del haz lleva el corte a -0.1 mm, fuera de la mesa, y además `safety.cfg` prohíbe quemar en una zona de mordaza de 0 a 25 mm; `verify` dice entonces `verdict: FAIL` y los motivos. Ponga su propia mesa (`bed_x_mm`, `bed_y_mm`) y sus zonas en el archivo de ajustes.

`plate.cfg` baja Z 0,1 mm en cada pasada de corte (`focus_step = -0.1`). Quite esa línea si su máquina no tiene eje Z controlado por software.

### 4. Encuadrar y después quemar

```bash
phoenix-laser frame frame.nc --gcode plate.nc --bed 300,200
phoenix-laser preview plate.nc plate-preview.svg
phoenix-laser checklist --lang es
```

`frame.nc` recorre el rectángulo del trabajo con el láser apagado (38,2 x 23,2 mm en 39,9, 39,9). Ejecútelo primero y mire por dónde va el cabezal. `checklist` imprime los pasos de una primera puesta en marcha para que una persona los marque. Después envíe `plate.nc` con el programa que use para su controlador.

## Parte 2: CNC

### 5. Un programa a partir del dibujo

```bash
phoenix-cnc --import examples/plate.dxf --out part.nc --lang en
phoenix-cnc --report part.nc --lang en
```

`--import` lee 3 trayectorias y escribe cortes sobre ellas, de 1 mm de profundidad en dos pasadas de 0,5 mm (`import_depth`, `import_pass`, `import_feed` en los ajustes de movimiento). La línea va sobre la propia trayectoria: no se compensa el radio de la fresa. `--report` termina con `1` y avisa de que se corta **con el husillo parado** y de que el programa no tiene fin.

### 6. Añadir el husillo y el final

Abra `part.nc` en un editor de texto. Ponga estas dos líneas al principio:

```text
M3 S10000
G4 P2
```

y estas dos al final:

```text
M5
M30
```

Guárdelo como `part-run.nc`. Use las revoluciones de su herramienta y material.

### 7. Comprobarlo

```bash
phoenix-cnc --report part-run.nc --lang en
phoenix-cnc --format grbl part-run.nc --lang en
eh3d-camdebug check part-run.nc --table 200,150 --require-end
```

El informe dice `Nothing looks wrong` y `eh3d-camdebug` dice `no findings`: 38 x 23 mm, Z de -1 a 5 mm. Añada `--clamp X0,Y0,X1,Y1,ALTURA` por cada mordaza. Estas comprobaciones leen el archivo; no conocen su material ni su herramienta.

### 8. Probarlo en la máquina simulada

```bash
phoenix-cnc part-run.nc
```

La ventana maneja una máquina **simulada** salvo que se le dé un puerto. Pulse **Iniciar**; **Pausa**, **Continuar** y **Detener programa** actúan sobre la ejecución. Un controlador GRBL real se elige con `--grbl PUERTO` (en una compilación con soporte serie) y además necesita `--start-real` junto con `--start`. Todos los dialectos de controlador se probaron solo contra simuladores. Antes del primer corte real: ponga el cero sin que la herramienta toque la pieza (**Cero XYZ**), haga una pasada por encima del material y tenga la mano en la parada de emergencia.

## El programa láser en CAM-DEBUGGER

`eh3d-camdebug check plate.nc --laser --table 300,200` también lee un programa láser. Con los pasos en Z de `focus_step` avisa de movimientos rápidos por debajo de la superficie (se toma Z = 0 como la cara del material): viene de los pasos de enfoque, así que júzguelo sabiendo dónde está su cero de Z.
