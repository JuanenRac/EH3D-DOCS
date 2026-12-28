# Guías de usuario

[English](README.md) · [Español](README_spa.md) · [Deutsch](README_deu.md) · [Français](README_fra.md) · [Italiano](README_ita.md) · [日本語](README_jpn.md) · [中文](README_zho.md) · [Português](README_por.md)

*Traducción sin revisión de un hablante nativo.*

Guías para quien quiere usar la suite. Las páginas de referencia un nivel más arriba ([SUITE_MAP.md](../SUITE_MAP.md), [CAPABILITY_MATRIX.md](../CAPABILITY_MATRIX.md), [ARCHITECTURE.md](../ARCHITECTURE.md)) describen lo que existe; estas dicen cómo usarlo. Cada guía está también en inglés, alemán, francés, italiano, japonés, chino y portugués europeo (enlaces al principio de cada página); las traducciones no las ha revisado un hablante nativo.

| Guía | Léala para |
|---|---|
| [OVERVIEW.md](OVERVIEW_spa.md) | saber qué hace cada programa y cómo se conectan |
| [GETTING_STARTED.md](GETTING_STARTED_spa.md) | probar la suite en un ordenador, sin ninguna máquina |
| [INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_spa.md) | descargar una release y comprobar quién la hizo |
| [WORKFLOW_PCB.md](WORKFLOW_PCB_spa.md) | pasar de una placa a los archivos Gerber, de taladrado, aislamiento, fresado de contorno, plantilla y colocación |
| [WORKFLOW_PRINT_LASER_CNC.md](WORKFLOW_PRINT_LASER_CNC_spa.md) | trabajar con una impresora 3D, un láser o una CNC |
| [FABRICATION_spa.md](FABRICATION_spa.md) | mandar un diseño a fábrica, saber quién puede leerlo y recibir los resultados |
| [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_spa.md) | poner en marcha el servidor y entrar desde la web, los programas y los teléfonos |
| [NODES_AND_SAFETY.md](NODES_AND_SAFETY_spa.md) | saber qué hacen las placas y de qué no le protege ningún software de la suite |
| [SETTINGS_FILES.md](SETTINGS_FILES_spa.md) | encontrar el archivo que guarda un ajuste |
| [TROUBLESHOOTING.md](TROUBLESHOOTING_spa.md) | entender un código de salida o una negativa |

Los trabajos paso a paso con todas las órdenes están en los [tutoriales](../tutorials/README_spa.md), entre ellos [el servidor en una Raspberry Pi CM5](../tutorials/TUTORIAL_SERVER_ON_CM5_spa.md).

Las palabras de la suite están en el [glosario](../GLOSSARY.md) (en inglés).

## Lea esto antes de que algo se mueva

**La suite se ha probado en ordenadores, no en máquinas.** La única excepción es el protocolo serie de EH3D-DRILLPRO, que ha movido los ejes de una Bungard CCD MTC (la búsqueda de referencia y los movimientos de cada eje). Ningún trabajo completo se ha ejecutado en una máquina. Ningún firmware de nodo o de pantalla táctil se ha ejecutado en una placa. Ningún láser ha quemado, ninguna impresora ha impreso y ninguna placa se ha fresado con un archivo de la suite. Una persona ha visto en pantalla, funcionando bien, las ventanas de EH3D-GERBERVIEWER, EH3D-STENCILCAM, EH3D-VISION-STUDIO, EH3D-AUTOLEVEL, EH3D-ISOCAM, EH3D-DRILLPRO, EH3D-ROUTEPRO, EH3D-BUNGARD-GUI (no su cambio de seguridad más reciente), EH3D-SUITE-LAUNCHER, EH3D-STUDIO y los programas PHOENIX (PCB, PNP, CAD, CNC, LASER y 3DP); las de los demás programas no se han mirado en una pantalla. Ver una ventana no dice nada del hardware: no se usó ninguna máquina, cámara ni impresora. Cuando una guía dice que algo funciona, significa que las pruebas de su repositorio pasan.

Un programa de la suite nunca es un sistema de seguridad. Mantenga la parada de emergencia, los finales de carrera y las protecciones de la máquina y de su controlador, y quédese junto a la máquina.
