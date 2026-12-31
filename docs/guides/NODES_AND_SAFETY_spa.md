# Nodos, pantallas táctiles y seguridad

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

*Traducción sin revisión de un hablante nativo.*

## La regla

**Ningún programa, nodo ni pantalla de la suite es un dispositivo de seguridad.** La parada de emergencia, los finales de carrera, las protecciones, el cerramiento y los enclavamientos pertenecen a la máquina y se cablean de forma que funcionen con todos los ordenadores y placas apagados. El software intenta fallar hacia parar y negarse, pero **nada de esto se ha demostrado en hardware real**: ningún firmware de la suite se ha grabado ni ejecutado en una placa.

## Las placas

| Placa | Para qué es | Estado |
|---|---|---|
| EH3D-NODE-BUNGARD (ESP32-S3) | pone en la red el puerto RS-232 de la unidad de control de una Bungard CCD, lee sus pilotos, mueve un husillo | el firmware compila; nunca ejecutado en una placa; la placa portadora es un diseño en papel |
| EH3D-NODE-BUNGARD-AUX (ESP32-S3) | en el cabezal de taladrado: altura de la mesa por láser, velocidad y temperatura del husillo, cámara, anillo de LED, una salida de protección | el firmware compila; nunca ejecutado; no se ha leído ningún sensor |
| EH3D-NODE-BUNGARD-HMI, EH3D-NODE-HMI-GUI (pantallas ESP32-P4) | panel táctil junto a una máquina | imágenes compiladas; nunca ejecutadas en un módulo; todavía sin enlace directo con una máquina |
| EH3D-NODE-PNP-HEAD, EH3D-NODE-PNP-FEEDER | cabezal y alimentadores de cinta de una máquina de colocación de componentes | reglas y un simulador; imágenes experimentales publicadas, **nunca ejecutadas en una placa** |

## Qué hace el nodo de la máquina cuando algo va mal (solo probado en un ordenador)

* Sin el token correcto no acepta nada que mueva; sin token configurado se niega a que lo controlen.
* Los bytes solo se aceptan mientras el enlace está armado.
* Un enlace que calla 3 segundos (`idle_ms`) o que se cae: se vacía la cola, se apagan los controladores de motor y la velocidad del husillo pasa a 0. Un interruptor, apagado por defecto, le permite terminar el trabajo en cola.
* Su panel tiene un botón de parada para los administradores.
* Tiene una **entrada física de parada de emergencia, apagada de fábrica** (`machine.estop`): mientras está apagada, el nodo no lee un pulsador cableado a ella. Actívela con `estop.enabled` (el panel vuelve a pedir la contraseña), cablee el pulsador como un lazo normalmente cerrado a masa a través de una entrada protegida (`docs/WIRING.md`) y pruébela, pulsando y soltando un cable (`docs/HARDWARE_CHECKLIST.md`). Detiene el husillo y el movimiento a través del firmware, así que no sustituye al circuito de parada de la máquina. El nodo no ve los finales de carrera salvo a través de los pilotos.
* El enlace no va cifrado. Mantenga los nodos en una red propia.

El nodo del cabezal de taladrado abre su salida de protección cuando el husillo va demasiado rápido o está demasiado caliente, y cuenta un sensor de temperatura mudo como caliente. Esa salida es una señal para la línea de parada de la unidad de control, no un sustituto de ella: cabléela de modo que un nodo muerto detenga el husillo.

Un nodo de colocación de componentes pasa a un estado seguro cuando deja de oír al servidor y espera a una persona.

## Primera puesta en marcha de un nodo (aún sin probar en una placa)

1. Descargue el `-complete.bin` de **su placa** y compruébelo ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_spa.md)).
2. Grábelo por cable: `python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`.
3. Conéctese al Wi-Fi `EH3D-SETUP-xxxxxx` que abre el nodo. Su contraseña es el código de configuración que se muestra en la consola USB del nodo.
4. Abra `http://192.168.4.1/`, cree el administrador y después configure la red y, en **Machine**, un token de 8 a 64 caracteres.

Este es el procedimiento de EH3D-NODE-BUNGARD (`docs/NODE_FIRMWARE.md`). Los demás nodos tienen su propio `README.md` y `docs/`. Cada repositorio de nodo tiene además `docs/USER_MANUAL.md` y `docs/WIRING_AND_FLASHING.md`, en ocho idiomas; el cableado de este nodo está también en `docs/WIRING.md`.

## Antes del primer trabajo en una máquina real

1. Lea `docs/HARDWARE_CHECKLIST.md` de cada placa que use, y el de EH3D-DRILLPRO para la conexión serie. Una prueba de parada fallida significa: no ejecute ningún trabajo.
2. Pruebe la parada de emergencia propia de la máquina con todo conectado, y otra vez con el ordenador apagado.
3. Fije los límites de recorrido, velocidad y husillo de su máquina, conservadores al principio.
4. Mueva cada eje a pasos pequeños sin broca en el husillo. Compruebe la dirección y la distancia con una regla.
5. Ejecute un trabajo en el aire, por encima de la pieza, antes de cortar.
6. Quédese junto a la máquina, con la parada al alcance, hasta que haya terminado.

## Interruptores conservadores a propósito

Los interruptores de seguridad del servidor y las barreras de las pantallas (confirmación en pantalla, parada de hardware enclavada, órdenes habladas apagadas) empiezan en la posición estricta. Un valor erróneo o desconocido en un archivo de ajustes se rechaza o vuelve al valor seguro por defecto. Aflojar uno es decisión suya: lea antes lo que hace.
