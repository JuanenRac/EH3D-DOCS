# Primeros pasos, sin ninguna máquina

[English](GETTING_STARTED.md) · [Español](GETTING_STARTED_spa.md) · [Deutsch](GETTING_STARTED_deu.md) · [Français](GETTING_STARTED_fra.md) · [Italiano](GETTING_STARTED_ita.md) · [日本語](GETTING_STARTED_jpn.md) · [中文](GETTING_STARTED_zho.md) · [Português](GETTING_STARTED_por.md)

*Traducción sin revisión de un hablante nativo.*

Esta página lleva un ordenador desde cero hasta un primer resultado. Nada de aquí mueve una máquina.

## 1. Elija cómo obtener un programa

* **Un paquete de release** (no hace falta compilador): descárguelo, compruébelo y descomprímalo: [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_spa.md).
* **Desde el código fuente**: necesita Git y una cadena de herramientas estable de Rust (el README de cada repositorio nombra la versión más antigua que funciona). Clone los repositorios **uno al lado de otro en una misma carpeta**, porque varios toman código de sus vecinos por su ruta. EH3D-COMMON y EH3D-CORE-LIBS son los vecinos habituales; ISOCAM necesita GERBERVIEWER, ROUTEPRO necesita DRILLPRO, el servidor necesita DRILLPRO y ROUTEPRO, y BUNGARD-GUI necesita COMMON, DRILLPRO y ROUTEPRO.

```text
workshop/
  EH3D-COMMON/
  EH3D-CORE-LIBS/
  EH3D-DRILLPRO/
  EH3D-ROUTEPRO/
  EH3D-GERBERVIEWER/
  EH3D-ISOCAM/
```

`python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO` (ejecutado en este repositorio) lista y clona lo que un repositorio necesita; solo se ha probado con repositorios de prueba.

## 2. Mire un fichero de placa

En EH3D-GERBERVIEWER:

```bash
cargo run --release -- info examples/sample.gtl examples/sample.ncd
cargo run --release -- render board.svg examples/sample.gtl examples/sample.ncd
```

`board.svg` se abre en cualquier navegador web. Con un paquete de release, sustituya `cargo run --release --` por `eh3d-gerberview`.

## 3. Genere recorridos de aislamiento

En EH3D-ISOCAM:

```bash
cargo run --release -- isolate examples/sample.gtl out.nc --passes 2
cargo run --release -- check examples/sample.gtl
```

`check` termina con el código 1 cuando encuentra un sitio donde la herramienta no cabe, y también cuando no ha podido examinar parte de la capa.

## 4. Ejecute el programa de taladrado en su simulador

En EH3D-DRILLPRO, ejecute `run.bat` (Windows) o `./run.sh` (Linux, macOS). Sin fichero de máquina, el trabajo se ejecuta en el simulador incorporado. Las pantallas clásicas usan `Alt` más la letra resaltada para abrir un menú; `Esc` vuelve atrás.

## 5. Abra una ventana

Los programas compilados con su ventana la abren al arrancar sin argumentos (desde el código fuente: `cargo run --release --features gui`, o el nombre del programa de ventana que indique el README). Una persona ha visto en pantalla, funcionando bien, las ventanas de EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (no su cambio de seguridad más reciente), EH3D-SUITE-LAUNCHER, EH3D-STUDIO y los programas PHOENIX (PCB, PNP, CAD, CNC, LASER y 3DP); las de los demás programas no se han mirado en una pantalla. Ver una ventana no dice nada del hardware: no se usó ninguna máquina, cámara ni impresora. Espere asperezas. Los idiomas son inglés, español, alemán, francés, italiano, japonés, chino y portugués europeo. El chino y el japonés necesitan una fuente CJK en el sistema.

## 6. Pruebe el servidor con una máquina simulada

Siga [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_spa.md): una máquina con la conexión `demo` es un simulador.

## Antes de conectar una máquina de verdad

Lea [NODES_AND_SAFETY.md](NODES_AND_SAFETY_spa.md). Después empiece con la parada de emergencia de la máquina al alcance de la mano, el husillo sin broca y sin ninguna pieza en la mesa.
