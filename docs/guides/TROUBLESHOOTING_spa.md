# Códigos de salida y solución de problemas

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

*Traducción sin revisión de un hablante nativo.*

## Códigos de salida de las herramientas de línea de órdenes

| Código | Significado |
|---|---|
| `0` | hecho |
| `1` | no hecho: una comprobación encontró algo o no pudo decidir, o no se pudo leer o escribir un archivo |
| `2` | uso incorrecto: una opción u orden desconocida, o falta algo |
| `3` | hecho con avisos (por ejemplo `eh3d-camdebug`, o una importación de `phoenix` que dejó algo fuera) |
| `10` | hay algo que hacer (el actualizador: hay una actualización disponible) |

No todos los programas siguen todavía la tabla; [CONVENTIONS.md](../CONVENTIONS.md) lista las diferencias. **Lea las últimas líneas de la salida**, que dicen qué falló. En un script, trate cualquier código distinto de 0 (y de 3, si los avisos le parecen aceptables) como una parada.

## Programas

| Lo que ve | Causa y qué hacer |
|---|---|
| Una compilación falla porque falta una carpeta `EH3D-...` | Clone ese repositorio al lado de este ([GETTING_STARTED.md](GETTING_STARTED_spa.md)) |
| Se rechaza un archivo de taladrado: sin formato de números | El archivo no dice cómo están escritos sus números. Averígüelo en el programa que lo hizo e indique `--drill-format` (`mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz`); una elección errónea desplaza los taladros |
| Un error nombra una línea de un archivo de ajustes | Una clave desconocida, repetida o fuera de rango: corrija esa línea |
| `check` o `simulate` termina con 1 pero no lista ningún problema | El resultado no es concluyente: parte del archivo no se pudo examinar |
| El archivo de salida ya existe | Varios programas nunca escriben encima de un archivo: elija otro nombre o use la opción `--force` o `--overwrite` si el programa la tiene |
| El trabajo se ejecuta pero ninguna máquina se mueve | No hay archivo de máquina, o `connection = demo`: eso es el simulador |
| Cuadrados vacíos en lugar de texto en chino o japonés | Instale una fuente CJK |
| Ninguna ventana en Linux | Una ventana necesita X11 o Wayland; por SSH use la versión `console` de DRILLPRO o ROUTEPRO |
| Un proyecto dice que está desfasado | El encargo cambió después de hacer el resultado: vuelva a hacer el resultado |

## Servidor

Los errores de la API son `{"error": "code", "detail": "..."}`.

| Lo que ve | Causa y qué hacer |
|---|---|
| Otros ordenadores no pueden conectarse | Por defecto solo escucha en este ordenador: vea `listen` y `network_open` |
| Sale con 1 al arrancar | El puerto está ocupado o no se puede abrir la carpeta de datos |
| Sale con 2 | Un ajuste o un archivo no superó la comprobación: ejecute `eh3d-server --check` |
| `403 https_required` | El cliente no está en una red privada: use el proxy HTTPS |
| `429 throttled` | Demasiadas contraseñas erróneas: espere |
| `403 forbidden` / `forbidden_scope` | El rol es demasiado bajo / al token le falta el permiso |
| Un teléfono o un navegador nuevo no puede arrancar un trabajo | No es un puesto registrado ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_spa.md)) |
| `409 machine_busy` | Un solo trabajo a la vez en una máquina |
| `422 wrong_machine` | Ese tipo de trabajo no puede ir a ese tipo de conexión |
| `409 question_changed` | El trabajo ahora pregunta otra cosa: léala de nuevo y conteste esa |
| `422 paths_changed` | Los ajustes de la máquina cambiaron desde que se hizo el trabajo: mire los nuevos recorridos y arranque otra vez |
| `422 no_work` | Se dejaron fuera todas las herramientas o taladros |
| Un trabajo de código G en una máquina `grbl` falla enseguida | El servidor se compiló sin `--features serial` |
| El `status` de `/api/v1/health` es `degraded` | El disco no admite ningún archivo, o un hilo falló: lea el registro y reinicie |

Cada código del servidor está listado en `docs/error-codes.json` de EH3D-SERVER, y las familias de códigos de la suite en [ERROR_CODES.md](../ERROR_CODES.md).

## Nodos

| Lo que ve | Causa y qué hacer |
|---|---|
| El nodo se niega a que lo controlen | No hay token configurado, o es erróneo |
| El panel responde `409 machine_armed` | Un programa tiene la máquina: no guarda ajustes hasta que la suelte |
| Ha perdido la contraseña | Mantenga BOOT ocho segundos dentro de los primeros treinta tras encender: se borran los ajustes y los usuarios (EH3D-NODE-BUNGARD) |
| El nodo vuelve a abrir `EH3D-SETUP-...` | No obtuvo dirección durante un tiempo: configure la red otra vez |

Estos datos vienen de la documentación del firmware, que no se ha ejecutado en una placa.

## Una descarga que no se verifica

No la ejecute. Descárguela otra vez de la página de releases del repositorio y compruebe la clave que usó ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_spa.md)).

## Informar de un problema

Abra una incidencia en el repositorio del programa con la versión, la orden, la salida y un pequeño archivo inventado que lo muestre. No pegue placas reales, tokens ni contraseñas. Informe de una vulnerabilidad en privado (`SECURITY.md` del repositorio).
