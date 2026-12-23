# Tutorial: de una pieza CAD a un fichero de impresión 3D

Haga una caja para electrónica con EH3D-PHOENIX-CAD, divídala en una bandeja y una tapa plana y convierta las dos en código G con EH3D-PHOENIX-3DP.

*Traducción sin revisión de un hablante nativo.*

**Qué se ha comprobado:** todas las órdenes de abajo se ejecutaron con los paquetes publicados para Windows (PHOENIX-CAD 0.2.2, PHOENIX-3DP 0.1.9). **No se ha impreso nada**, ningún perfil de impresora se ha probado en una impresora y ningún otro programa CAD ni laminador ha abierto los ficheros.

## Antes de empezar

Descargue los dos paquetes y compruébelos: [INSTALL_AND_VERIFY.md](../guides/INSTALL_AND_VERIFY_spa.md) (en inglés). Ejecute cada programa desde su carpeta o dé la ruta completa (en Windows PowerShell, `.\nombre`). Todas las órdenes aceptan `--lang en|es|de|fr|it|ja|zh|pt`; aquí se usa `en` para que los mensajes citados sean exactos.

## 1. Crear un proyecto

```bash
eh3d-phoenix-cad templates
eh3d-phoenix-cad new --template box --out box.phoenixproj
eh3d-phoenix-cad check box.phoenixproj --lang en
```

Las plantillas son `box`, `plate`, `frame` y `assembly`. La caja mide 104 x 64 x 35 mm por fuera y 100 x 60 x 30 mm por dentro, con puerto USB, rejilla de ventilación, esquinas redondeadas, cuatro torretas y tapa. `check` lista cada paso como `valid` y dice `It fits` con el margen que queda alrededor de la placa.

## 2. Cambiar una medida

```bash
eh3d-phoenix-cad variables box.phoenixproj --text --lang en
eh3d-phoenix-cad variables box.phoenixproj --set length --value 100 --lang en
```

`length` y `width` son las medidas interiores en milímetros. Cámbielas por las suyas y vuelva a ejecutar `check`. El tutorial mantiene 100 y 60.

## 3. Quitar el paso de la tapa

Con la tapa activada, el STL exportado es **un solo cuerpo cerrado**: la tapa va unida a la caja. Para imprimir la bandeja abierta, guarde una variante con la tapa apagada y aplíquela:

```bash
eh3d-phoenix-cad variants box.phoenixproj --steps --lang en
eh3d-phoenix-cad variants box.phoenixproj --set print --step lid --state off --lang en
eh3d-phoenix-cad variants box.phoenixproj --apply print --lang en
```

`--apply` guarda el proyecto con el paso `lid` suprimido.

## 4. Exportar y partir en dos

La pared superior de la caja empieza en Z = 32 mm (2 mm de suelo y 30 mm de interior). Exporte el STL y córtelo ahí:

```bash
eh3d-phoenix-cad export box.phoenixproj --format stl --out box.stl
eh3d-phoenix-cad mesh-clip box.stl tray.stl --axis z --at 32 --keep below
eh3d-phoenix-cad mesh-clip box.stl lid.stl --axis z --at 32 --keep above
eh3d-phoenix-cad mesh-transform lid.stl lid-flat.stl --move 0:0:-32
eh3d-phoenix-cad mesh-check tray.stl --lang en
eh3d-phoenix-cad mesh-check lid-flat.stl --lang en
```

`tray.stl` mide 104 x 64 x 32 mm y `lid-flat.stl` 104 x 64 x 3 mm; los dos terminan con `Printable: closed, wound the same way everywhere and holds volume`. **La tapa hecha así es una placa lisa: no tiene agujeros para tornillos ni labio de centrado.** Un fichero que ya existe no se sobrescribe salvo que añada `--overwrite`.

En la ventana (`eh3d-phoenix-cad box.phoenixproj`) la misma exportación está en el menú **Exportar**.

## 5. Elegir impresora y ver si cabe

```bash
phoenix-3dp printers --search MK4
phoenix-3dp info tray.stl --printer prusa-mk4s
phoenix-3dp fit tray.stl --printer prusa-mk4s
phoenix-3dp filaments --printer prusa-mk4s
```

La impresora es un nombre de la lista; use la suya. `printers` marca los perfiles que no se han verificado.

## 6. Laminar

```bash
phoenix-3dp slice tray.stl --printer prusa-mk4s --process standard --report --out tray.gcode
phoenix-3dp slice lid-flat.stl --printer prusa-mk4s --process standard --out lid.gcode
phoenix-3dp check-profile prusa-mk4s --gcode tray.gcode
```

Los procesos son `draft`, `standard`, `fine` y `strong`; `--set "clave=valor;clave=valor"` cambia ajustes sueltos y `--filament ID` elige un filamento de la lista. En este ejemplo la bandeja tiene 160 capas y unas 3 h de tiempo estimado, y la tapa 15 capas y alrededor de 1 h. El tiempo es una estimación. Una temperatura o velocidad por encima del límite del perfil se rechaza, nunca se rebaja; `check-profile` dice qué límites no pudo comprobar porque el fabricante no los declara.

## Antes de imprimir

Abra el código G en un visor y mire las primeras capas, compare las líneas de arranque con su impresora (`G28`, temperaturas) y quédese junto a ella en la primera prueba. Las piezas no se han impreso: mida el ajuste de su placa y de la tapa en una primera impresión.
