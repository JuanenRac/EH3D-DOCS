# Fabricación: del diseño a la fábrica y vuelta

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

Un proyecto `.eh3d` puede llevar lo que otra persona necesita para fabricar el producto, y traer de vuelta lo fabricado. Esta guía dice qué entra, quién puede verlo y qué sale. El trabajo con todas las órdenes está en el [tutorial](../tutorials/TUTORIAL_FABRICATION_spa.md), con un ejemplo inventado.

**Probado solo en ordenadores.** No ha participado ninguna fábrica, montador, programador de chips ni instrumento, y no ha vuelto ningún lote real. El formato es la versión 1.1 de [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC). Los programas descritos aquí pueden ser más nuevos que su última release: mira el CHANGELOG de cada uno.

## Las ramas

| Rama | Qué contiene |
|---|---|
| `code` | las fuentes de cada proyecto de software, la orden de compilación como texto, el inventario de licencias |
| `firmware` | las imágenes compiladas con tamaño, SHA-256 y dirección, los pasos de programación, el inventario de licencias |
| `assembly` | piezas, pasos de montaje con imágenes, pares de apriete |
| `test` | el plan de pruebas: pasos, instrumentos, límites, el firmware usado para probar |
| `production` | lotes y unidades: números de serie, qué se programó y midió, no conformidades |
| `product` | variantes, etiquetas, embalaje, manuales, declaraciones, repuestos, dirección de soporte |

Las demás ramas del proyecto (placa, datos de fabricación, colocación, CAD, programas de máquina) no se repiten aquí. Nada de una rama se compila, ejecuta ni programa porque un programa abra el archivo. Un límite del plan de pruebas es información: no autoriza una tensión ni un movimiento.

## Dónde se hace

| Tarea | EH3D-STUDIO con EH3D-SERVER | EH3D-SUITE-LAUNCHER (sin servidor) | `eh3d-project` de EH3D-COMMON |
|---|---|---|---|
| Escribir las ramas | formularios para `code`, `firmware`, `assembly`, `test`, `product` | solo las lista | desde una carpeta por rama |
| Hacer un paquete firmado | sí; la firma se hace con `eh3d-project sign-request` | sí | sí |
| Cifrar ramas con contraseña | al hacer el paquete | no | `encrypt-branch` |
| Importar los resultados de un lote | sí, con la clave pública de la fábrica | sí | sí |
| Aceptar resultados sin firma verificada | no se ofrece | solo con una opción apagada de serie | solo con `--accept-unsigned` |

En Studio es la tarjeta **Fabricación** de la página **Diseño y fábrica**. Necesita el interruptor `fabrication_enabled` del servidor, apagado hasta que lo encienda un administrador; mientras tanto el servidor responde `409 fabrication_off`. Las apps de móvil y las pantallas táctiles no tienen sección de Fabricación.

## Quién ve qué en el servidor

| Acción | Rol mínimo |
|---|---|
| Ver las ramas, descargar un archivo de ellas, ver qué llevaría un paquete | visor |
| Crear un archivo, escribir una rama, hacer y firmar un paquete, revisar e importar resultados | operador |
| El perfil `developer`, o un paquete con fuentes marcadas | administrador |
| Leer las fuentes, o descargar el archivo completo de un proyecto que las contiene | administrador |

Un token necesita además los permisos `projects:read` o `projects:write`, y la persona debe tener acceso al proyecto. El lanzador y la línea de órdenes no tienen roles: quien pueda leer el archivo puede leer todo lo que no esté cifrado.

## Fuentes, secretos y licencias

* **Fuentes** son `code`, el diseño de `cad` y los originales importados bajo `origin/`. Solo salen con el perfil `developer`, o cuando una persona las marca a mano para esa exportación.
* **Secretos:** se rechazan al escribir una rama y al hacer un paquete: claves privadas, contraseñas y tokens guardados. Una comprobación de nombres y texto no encuentra todos los secretos; mira la lista de archivos antes de enviarlo.
* **Licencias:** `firmware` no puede salir sin su inventario. Un componente copyleft o de licencia desconocida se nombra en un aviso. El programa no decide si tienes que ofrecer las fuentes.
* **Cifrado:** los nombres, tamaños y la lista de ramas siguen legibles. Envía la contraseña por otra vía que el archivo. El servidor no cifra `common`, `firmware` ni `production`.
* **Datos personales:** no se admiten en `production`: operarios y puestos son códigos. Una nota es texto libre, así que lee las que recibas.

## El paquete para la fábrica

| Perfil | Ramas que toma |
|---|---|
| `pcb-fab` | `manufacturing`, y `pcb` si la añades |
| `assembly` | `manufacturing`, `pnp`, `assembly`, y `pcb` si la añades |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` |
| `developer` | todas las ramas, fuentes incluidas |
| `return` | solo `production` (lo que devuelve la fábrica) |

Un perfil toma solo las ramas que tiene el proyecto. El paquete es un archivo nuevo; el proyecto no cambia. Se muestra antes de escribirlo y se firma con la clave Ed25519 del propietario, en su ordenador. La clave secreta nunca se envía al servidor y el navegador nunca la pide. Entrega a la fábrica la clave pública (el archivo `.pub`) por una vía distinta del paquete.

## Lotes y resultados

La fábrica devuelve un archivo por lote, firmado con su propia clave. El propietario lo importa: un lote de otro proyecto se rechaza, una devolución sin firma que verifique con la clave que das se rechaza, y un lote que ya está con otro contenido solo se sustituye si lo dices. Importar quita la firma del proyecto: vuelve a firmarlo.

## Lo que no hace

No programa chips, no maneja instrumentos de prueba ni comprueba que la fábrica hiciera lo que dice el plan. Los resultados de programación son lo que escribió la fábrica. Grabar por cable no comprueba la firma de una imagen salvo que lo haga el propio chip. Una firma dice quién hizo el archivo, no que el producto sea seguro ni cumpla una norma. Un ejemplo con firmware real es el [piloto de fabricación de EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_spa.md); su prueba en placa está pendiente.
