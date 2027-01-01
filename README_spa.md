<!-- =============================================================================
EH3D-DOCS
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/EH3D_DOCS_BANNER.svg" alt="EH3D-DOCS banner" width="100%">
</p>

# 📚 EH3D-DOCS

<p align="center"><a href="README.md">🇺🇸 English</a> | 🇪🇸 <b>Español</b> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### El mapa, la arquitectura y el estado honesto de la EH3D Fabrication Suite: para qué sirve cada repositorio, qué se ha probado y qué todavía no se ha ejecutado en una máquina

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Markdown%20%2B%20Python-blue.svg" alt="Markdown and Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.2-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Comprobación de honestidad - lo que se ejecuta hoy:** documentos y las herramientas de la suite, que se ejecutan en un ordenador y en ningún otro sitio (la comprobación del repositorio y los dibujantes de las imágenes que lleva cada repositorio, el contrato entre los repositorios, los scripts que suben una versión y preparan una publicación, el script que prepara un espacio de trabajo y el que crea un repositorio nuevo). La suite está en sus primeros pasos: hay cuarenta y dos repositorios publicados (las bibliotecas, los programas Bungard, el servidor y Studio, los nodos y las pantallas táctiles, las aplicaciones de móvil, los programas de CAM y de utilidad, los actualizadores, este, la app de reloj y nueve bibliotecas y herramientas iniciales del proyecto de diseño electrónico, cada una con una primera versión y código inicial) y dos son solo previstos (el mando para pantallas táctiles pequeñas y el adaptador a HYDRA-UMC). Todo lo publicado se ha probado en un ordenador y las interfaces hablan los ocho idiomas de la suite; de toda la suite solo el protocolo serie de EH3D-DRILLPRO ha movido una máquina real (la referencia y los movimientos de cada eje en una Bungard CCD MTC), y ningún trabajo completo se ha ejecutado todavía en una máquina. 68 pruebas cubren la comprobación del repositorio.

---

> **Estado de seguridad (safety) y de seguridad informática:** este repositorio no ejecuta nada en una máquina y no es un sistema de seguridad (safety). Un documento de aquí nunca sustituye los límites, los enclavamientos y la parada de emergencia de la máquina y de su controlador.

## 📋 De un vistazo

| | |
|---|---|
| Versión | `0.2.2` |
| Madurez | Funcional |
| Pruebas | 722 |
| Pila tecnológica | Markdown, con herramientas en Python 3.10+ |
| En hardware real | No aplica: documentación |

**Ir a:** [Resumen](#-resumen) · [Arquitectura](#-arquitectura) · [Inicio rápido](#-inicio-rápido) · [Pruebas](#-pruebas) · [Estructura](#-estructura-del-repositorio) · [Relacionados](#-proyectos-relacionados)

## 🚦 Estado del proyecto

Cada línea es una parte de este repositorio y la luz dice hasta dónde llega hoy. Se escribe con lo que el repositorio puede demostrar (pruebas, compilaciones, ejecuciones), no con lo previsto.

🟢 Hecho y verificado · 🟡 Funciona, con límites conocidos · 🟠 Hecho a medias o sin verificar · 🔴 Sin hacer o sin funcionar

| Área | Estado | Qué significa aquí |
|---|---|---|
| Comprobaciones del repositorio | 🟡 | La comprobación del repositorio, la de los enlaces entre los documentos y las pruebas de las herramientas se ejecutan en el CI y pasan. |
| Pruebas | 🟠 | 722 pruebas de las herramientas pasan en un ordenador, algunas sobre pequeños repositorios de juguete; los documentos y las afirmaciones que contienen se leen y comprueban a mano y con los scripts. |
| Contrato de la suite | 🟡 | El contrato entre los repositorios lee cada manifiesto con el analizador del Updater y avisa de las desviaciones (puertos, idiomas del README, herramientas compartidas, formularios de incidencias); se lanza a mano, en un ordenador o arrancando su flujo: un mapa atrasado respecto a una release publicada lo hace fallar y lo demás son avisos, y los repositorios que nombra se ponen al día uno a uno. |
| Herramientas de versión y publicación | 🟠 | Los scripts que suben una versión, escriben las notas y comprueban una publicación, y el flujo de validación reutilizable, están probados sobre repositorios de juguete; ningún repositorio ha publicado todavía una versión con ellos. |
| Espacio de trabajo y repositorios nuevos | 🟠 | Los scripts que listan y clonan lo que necesita un repositorio y que crean un repositorio nuevo están probados sobre repositorios de juguete en una carpeta temporal; ninguno ha preparado aún un espacio de trabajo real ni creado un repositorio real. |
| Mapa y matriz de capacidades | 🟡 | El mapa de la suite, las notas de arquitectura y la matriz de capacidades cubren los cuarenta y cuatro repositorios: los cuarenta y dos publicados con la versión de cada uno (nueve son bibliotecas y herramientas iniciales con código y pruebas) y dos previstos (un alcance escrito y sin código); se escriben a mano y pueden quedar por detrás de los repositorios. |
| Hardware real | 🟡 | No aplica: documentación, nada aquí se ejecuta en hardware. |
| Documentación | 🟡 | README en ocho idiomas, comprobado contra el manifiesto y el registro de cambios en cada cambio. |

## 🎯 Resumen

* **El mapa de la suite:** cada repositorio, para qué sirve y si está publicado, empezado (código con pruebas y sin versión todavía) o solo previsto.
* **La arquitectura:** las dos bibliotecas compartidas, los programas que deben depender de ellas y nunca entre sí, el nodo y el servidor que llegan a la máquina, y las reglas que sigue cada repositorio.
* **La matriz de capacidades:** qué se ha probado en un ordenador y qué se ha ejecutado en una máquina (solo el protocolo de EH3D-DRILLPRO, en una máquina), para que nadie tenga que adivinar.
* **Las convenciones:** el manifiesto que lleva cada repositorio, la comprobación del repositorio y los archivos README en ocho idiomas.
* **Las comprobaciones y las herramientas:** la comprobación del repositorio, la de los enlaces entre los documentos, los dibujantes de las dos imágenes del README y las luces de estado, copiados en cada repositorio desde este (`tools/sync_shared_tools.py` dice quién va por detrás), y el verificador de la convención de códigos de salida; `banner_check.py` comprueba que el texto de cada banner dice lo que dice el manifiesto, y `docs/vendored.lock` anota el origen y la versión de cada herramienta compartida.
* **El contrato de la suite:** `tools/suite_contract.py` comprueba las relaciones que ningún repositorio puede comprobar por sí solo: cada manifiesto se lee con el analizador del Updater y lleva el nombre de su carpeta, una dependencia de un hermano por ruta dice qué versión necesita, las versiones del mapa son las últimas releases, las pantallas y el servidor coinciden en el puerto, el validador compartido es el mismo en todas partes, `docs/suite.json` coincide con los sitios que repiten sus valores y cada repositorio tiene los formularios de incidencias. La mayoría de los hallazgos son avisos; un mapa atrasado respecto a una release publicada o un manifiesto que no se puede leer es un error.
* **Versiones, publicaciones y trabajo nuevo:** `bump_version.py`, `release_notes.py`, `prerelease_check.py`, `readme_staleness.py` y `vendored_tools_report.py` ([docs/RELEASING.md](docs/RELEASING.md)), un flujo de validación reutilizable ([docs/REUSABLE_VALIDATION.md](docs/REUSABLE_VALIDATION.md)), `bootstrap_workspace.py` para traer lo que necesita un repositorio y `new_repo.py` para crear un repositorio nuevo. `bump_version.py` también sube las dependencias internas que piden una versión mínima, las entradas de `Cargo.lock` de los paquetes de un espacio de trabajo y el manifiesto del actualizador de toda la familia.
* **Cómo se actualiza:** un PC de desarrollo toma las **releases firmadas de una carpeta** con EH3D-UPDATER, sin GitHub; la CM5 del taller se actualiza **por releases**, subidas en la página de Studio o descargadas de GitHub ([docs/UPDATING.md](docs/UPDATING.md)). Cómo se hacen las releases, se guardan en `dist` y se comprueban sin GitHub está en [docs/LOCAL_WORK.md](docs/LOCAL_WORK.md).
* **Las guías comunes:** lo que comparten varios repositorios se escribe aquí una sola vez y los repositorios lo enlazan: el marco de paneles de los programas, el contrato de ajustes y los clientes que lo siguen, los códigos de error y sus tablas, el paso a un solo lector de Gerber y Excellon, las bases de datos comunes, la cadena de publicación y las lecciones del CI, las reglas de diseño, los cinco documentos de cada repositorio, el glosario de nombres, el archivo de proyecto `.eh3d` y el aspecto que comparten los programas PHOENIX.

## 🧩 Papel en EH3D

EH3D-DOCS es donde se describe la suite en su conjunto. Cada repositorio se describe a sí mismo en su README; este dice cómo encajan, cuáles existen y qué se ha ejecutado de verdad.

## 🏛️ Arquitectura

<p align="center">
  <img src="images/architecture.svg" alt="Arquitectura de EH3D-DOCS: quién lo usa, qué contiene y de qué depende" width="100%">
</p>

Cómo encajan las partes de este repositorio: quién lo usa, qué contiene y de qué depende. La imagen se dibuja desde `docs/architecture.json` y se comprueba contra el código.

## 🔒 Seguridad y protección

Este repositorio no tiene ningún programa que reciba entradas de fuera; lo que defiende es la exactitud y la limpieza de lo que publica.

| Amenaza | Defensa |
|---|---|
| Una afirmación de que la suite hace más de lo que hace | la matriz de capacidades separa «probado en un ordenador» de «ejecutado en una máquina», y un repositorio figura como previsto hasta que tenga código que cualquiera pueda ejecutar |
| Una referencia privada, una persona o una herramienta que no debe ser pública | `tools/ci_validate.py` falla con las palabras que nunca deben aparecer en un archivo público, en cada archivo de texto |
| Un enlace roto entre los documentos | `tools/check_links.py` falla cuando un enlace relativo de un archivo Markdown apunta a un archivo que no existe |
| Un idioma del README que se desvía de los demás | la comprobación compara la estructura de los encabezados, los semáforos del estado del proyecto y la versión en los ocho archivos |
| Archivos que no deben versionarse (compilaciones, claves, registros, archivos grandes) | la comprobación del repositorio rechaza carpetas de compilación, carpetas privadas, archivos de claves y de registros y archivos de más de 1,5 MB bajo control de versiones |

## 🔌 Interfaces

| Interfaz | Qué es | Dónde |
|---|---|---|
| Los documentos | Markdown: el mapa, la arquitectura, la matriz de capacidades, las convenciones y las guías de actualización y de publicación | [docs/](docs/SUITE_MAP.md) |
| La comprobación del repositorio | `python -I tools/ci_validate.py` imprime `CI_VALIDATION=PASS` o lista lo que falla | `tools/ci_validate.py` |
| La comprobación de enlaces | `python -I tools/check_links.py` imprime `LINKS=PASS` o lista los enlaces rotos | `tools/check_links.py` |
| Las pruebas de la comprobación | `python -I -m unittest discover -s tools -p "test_*.py"` | `tools/test_ci_validate.py` |
| El contrato de la suite | `python -I tools/suite_contract.py --workspace ..` imprime `SUITE_CONTRACT=PASS` o lista los hallazgos; `--write-map` pone las versiones de los manifiestos en el mapa | `tools/suite_contract.py` |
| La paridad de los ocho idiomas | `python -I tools/i18n_parity.py --workspace ..` imprime `I18N_PARITY=PASS` o la lista de fallos | `tools/i18n_parity.py` |
| Las herramientas compartidas | `python -I tools/sync_shared_tools.py` dice qué repositorios tienen una copia distinta | `tools/sync_shared_tools.py` |
| Versiones y publicaciones | `bump_version.py`, `release_notes.py`, `prerelease_check.py`, `readme_staleness.py`, `vendored_tools_report.py` | [docs/RELEASING.md](docs/RELEASING.md) |
| El flujo reutilizable | validación con `on: workflow_call`, para que la llamen los repositorios | [docs/REUSABLE_VALIDATION.md](docs/REUSABLE_VALIDATION.md) |
| El espacio de trabajo | `bootstrap_workspace.py` lista y clona lo que necesita un repositorio; `new_repo.py` crea un repositorio nuevo | `tools/bootstrap_workspace.py`, `tools/new_repo.py` |
| Los códigos de salida | `0`, `1`, `2`, `3` y `10`; `exit_conventions.py` comprueba las herramientas contra ellos | [docs/CONVENTIONS.md](docs/CONVENTIONS.md) |

## ⚙️ Configuración

Las herramientas necesitan Python 3.10 o posterior y ninguna instalación, y leen los archivos del repositorio en el que viven. Las reglas que aplican están en el código de `tools/ci_validate.py`, y los valores de la suite que repiten varios repositorios están en `docs/suite.json`:

| Regla | Límite | Dónde |
|---|---|---|
| Tamaño de un archivo versionado | como máximo 1 500 000 bytes | `MAX_TRACKED_BYTES` |
| Idiomas del README | ocho archivos, con la misma estructura de encabezados y los mismos semáforos | `LANGUAGES` |
| Campos del manifiesto | los 14 campos de `REQUIRED`; la versión del manifiesto es la de `VERSION` (`native_version`) y la de la entrada más reciente del registro de cambios | `REQUIRED` |
| Las constantes de la suite | el puerto del servidor, el esquema del manifiesto, los ocho idiomas del README, el campo de rpm, la forma de una versión, los formularios de incidencias | `docs/suite.json` |
| Excepciones conocidas del contrato | un `check repositorio` por línea, que se quita al arreglar la causa | `docs/suite_contract_allow.txt` |
| Lo que un repositorio añade a la comprobación | por ejemplo las carpetas que el rastreo de palabras prohibidas se salta | `tools/ci_config.json` de cada repositorio |

## 🚀 Inicio rápido

Necesitas Python 3.10 o posterior; no hay nada que instalar.

```bash
python -I tools/ci_validate.py
python -I tools/check_links.py
python -I tools/suite_contract.py --workspace ..
python -I tools/bootstrap_workspace.py --workspace .. EH3D-DRILLPRO
python -I -m unittest discover -s tools -p "test_*.py"
```

Para leer los documentos, empieza por [el mapa de la suite](docs/SUITE_MAP.md).

## 🧪 Pruebas

Las herramientas tienen 722 pruebas (`python -I -m unittest discover -s tools -p "test_*.py"`), y pasan. El CI ejecuta la comprobación del repositorio (`tools/ci_validate.py`), la de los enlaces entre los documentos (`tools/check_links.py`), las comprobaciones de las dos imágenes y esas pruebas; el contrato de la suite tiene un flujo propio, que se lanza a mano. Los documentos no tienen más pruebas que esas: lo que afirman se mantiene honesto con la matriz de capacidades y leyéndolos. El CI mide además cuánto del código de las herramientas ejecutan esas pruebas y falla si baja del 85 %.

## 🏗️ Compilación y publicación

La versión vive en el archivo `VERSION` y en `eh3d.project.json`, y cada versión tiene su entrada en [CHANGELOG.md](CHANGELOG.md). No hay nada que compilar; las versiones se publican en GitHub.

## 📂 Estructura del repositorio

<p align="center">
  <img src="images/repository-structure.svg" alt="Estructura del repositorio EH3D-DOCS" width="100%">
</p>

<details>
<summary>Versión en texto del árbol</summary>

```text
EH3D-DOCS/
├── docs/
│   ├── NOT_YET.md                               buenas ideas fuera de esta versión, con el porqué y el cuándo
│   ├── REQUIREMENTS.md                          el registro de requisitos: estado, evidencia y la prueba de cada uno
│   ├── SCOPE.md                                 para qué sirve, límites y qué no decide nunca
│   ├── STATUS.md                                qué existe, qué falta y qué sigue abierto
│   ├── SUITE_MAP.md                             cada repositorio y si existe ya
│   ├── ARCHITECTURE.md                          las capas y las reglas
│   ├── CAPABILITY_MATRIX.md                     qué se ha probado y qué se ha ejecutado en una máquina
│   ├── CONVENTIONS.md                           el manifiesto, la comprobación, los README
│   ├── UPDATING.md                              cómo se actualizan la CM5 y un PC
│   ├── LOCAL_WORK.md                            hacer, guardar e instalar releases sin GitHub
│   ├── RELEASING.md                             subir una versión y publicar con los scripts
│   ├── REUSABLE_VALIDATION.md                   el flujo de validación que pueden llamar los repositorios
│   ├── VENDORED_TOOLS_REPORT.md                 las herramientas copiadas en los repositorios que nadie usa
│   ├── DOCKING.md                               el marco de paneles y menús de los programas
│   ├── CLIENT_SYNC.md                           el contrato de ajustes y los clientes que lo siguen
│   ├── ERROR_CODES.md                           las familias de códigos y las tablas de los clientes
│   ├── GERBER_MIGRATION.md                      un solo lector de Gerber y Excellon y nuestra geometría 2D
│   ├── MATERIALS_DATA.md                        las bases de datos comunes y cómo aportar datos
│   ├── RELEASE_CHAIN.md                         de main a un binario firmado, y las lecciones del CI
│   ├── DESIGN_RULES.md                          las reglas de diseño de toda la suite: seguridad, evidencia, datos
│   ├── DOCS_TEMPLATE.md                         los cinco documentos de cada repositorio y a quién le faltan
│   ├── GLOSSARY.md                              los nombres de la suite, una línea cada uno
│   ├── TRANSLATION_GLOSSARY.md                  una palabra por término en los ocho idiomas
│   ├── PROJECT_FILE.md                          el proyecto .eh3d: ramas, adjuntos, visor y firmas
│   ├── PHOENIX_FAMILY.md                        los programas PHOENIX: color, ventana Acerca de y recientes
│   ├── guides/                                  guías: instalar, usar, servidor, 8 idiomas
│   ├── tutorials/                               tutoriales de principio a fin, 8 idiomas
│   ├── suite.json                               las constantes de la suite
│   ├── suite_contract_allow.txt                 las excepciones conocidas del contrato
│   ├── templates/                               la plantilla de un repositorio nuevo
│   └── architecture.json structure.json         los datos de las dos imágenes
├── tools/                                       las comprobaciones, el contrato, los scripts de versión y publicación y sus pruebas
├── registry/                                    los registros de códigos del contenedor y de la identidad y sus pruebas
├── images/                                      banner y las imágenes de Arquitectura y Estructura del repositorio
├── .github/                                     flujos de CI y del panel, plantillas de issues y pull requests
├── eh3d.project.json                            manifiesto: versión, rol, madurez y comando de compilación
├── VERSION                                      la versión de los documentos
├── CHANGELOG.md                                 qué cambió en cada versión
├── AGENTS.md                                    las reglas para quien cambie el repositorio
├── SECURITY.md SUPPORT.md                       cómo informar de una vulnerabilidad y dónde preguntar
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   cómo contribuir, el código de conducta y la licencia
```

</details>

## 🗺️ Hoja de ruta y límites conocidos

**Límites conocidos hoy**

* El mapa, las notas de arquitectura y la matriz de capacidades se escriben a mano; `tools/suite_contract.py`, ejecutado a mano, compara las versiones del mapa con los repositorios; el resto del texto no lo comprueba nada, así que pueden quedar por detrás.
* Solo los repositorios publicados se describen con detalle; los programas empezados y los previstos son una línea del mapa cada uno, marcada como tal.
* Los documentos no tienen más pruebas propias que la comprobación del repositorio y la de los enlaces.
* Los scripts de publicación, de espacio de trabajo y de repositorio nuevo solo se han probado en repositorios de juguete; ninguno se ha usado aún en una publicación real ni para crear un repositorio real.
* Nada arranca solo el contrato de la suite, la mayoría de sus hallazgos son solo avisos, y varios repositorios siguen con una copia anterior del validador compartido.

**Siguiente**

* Mantener el mapa y la matriz de capacidades al ritmo de cada repositorio cuando se publica o cambia.
* Comprobar el mapa contra los manifiestos de los repositorios, para que un repositorio nuevo no pueda faltar en él.
* Usar los scripts en la próxima publicación real, adoptar el flujo reutilizable en los repositorios y hacer que también fallen los avisos del contrato de la suite cuando desaparezcan los conocidos.

## 🌍 Idiomas

El README y los textos existen en inglés, español, francés, italiano, alemán, chino, japonés y portugués de Portugal.

## 🔗 Proyectos relacionados

* [EH3D-COMMON](https://github.com/JuanenRac/EH3D-COMMON): el contenedor de proyecto, los tipos de máquina y la base de firmware de los nodos
* [EH3D-CORE-LIBS](https://github.com/JuanenRac/EH3D-CORE-LIBS): los lectores de Gerber, Excellon y G-code
* [EH3D-DRILLPRO](https://github.com/JuanenRac/EH3D-DRILLPRO) y [EH3D-ROUTEPRO](https://github.com/JuanenRac/EH3D-ROUTEPRO): los programas de taladrado y de fresado
* [EH3D-BUNGARD-GUI](https://github.com/JuanenRac/EH3D-BUNGARD-GUI) y [EH3D-PHOENIX-CNC](https://github.com/JuanenRac/EH3D-PHOENIX-CNC): la interfaz moderna de las máquinas Bungard y el programa de control de máquina
* [EH3D-SERVER](https://github.com/JuanenRac/EH3D-SERVER) y [EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD): el centro de los programas y el nodo que llega a la máquina
* [EH3D-STUDIO](https://github.com/JuanenRac/EH3D-STUDIO), [EH3D-NODE-BUNGARD-HMI](https://github.com/JuanenRac/EH3D-NODE-BUNGARD-HMI) y [EH3D-NODE-BUNGARD-AUX](https://github.com/JuanenRac/EH3D-NODE-BUNGARD-AUX): el panel de configuración del servidor (con sus actualizaciones desde GitHub), la pantalla táctil de la máquina y el nodo del cabezal de taladro (cámara por RTSP y ONVIF, láser que mide la mesa, velocidad y temperatura del husillo)
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER) y [ELECTRO-HOBBY-3D-UPDATER](https://github.com/JuanenRac/ELECTRO-HOBBY-3D-UPDATER): instalan y actualizan los repositorios
* [EH3D-PHOENIX-PCB](https://github.com/JuanenRac/EH3D-PHOENIX-PCB) y [EH3D-PHOENIX-CAD](https://github.com/JuanenRac/EH3D-PHOENIX-CAD) (diseño electrónico y mecánico, ambos con una primera versión) y los otros nueve repositorios del proyecto de diseño electrónico y sus puentes (el laboratorio, el verificador, el laboratorio térmico, el adaptador a HYDRA-UMC): todos con una primera versión de código inicial, salvo el adaptador a HYDRA-UMC, solo previsto

## 📚 Documentación

* [El mapa de la suite](docs/SUITE_MAP.md), [la arquitectura](docs/ARCHITECTURE.md), [la matriz de capacidades](docs/CAPABILITY_MATRIX.md) y [las convenciones](docs/CONVENTIONS.md).
* [Publicar una versión](docs/RELEASING.md), [cómo se mantienen actualizadas las máquinas](docs/UPDATING.md) y [la validación reutilizable](docs/REUSABLE_VALIDATION.md).
* **[Guías de usuario](docs/guides/README.md)** (en ocho idiomas, sin revisión de un hablante nativo): primeros pasos, instalar y verificar las descargas, flujos de trabajo, servidor y clientes, nodos y seguridad, ajustes y solución de problemas.
* **[Tutoriales](docs/tutorials/README.md)** (en ocho idiomas): de una PCB a los programas Bungard, de una pieza CAD a un archivo de impresión 3D y una chapa en el láser y en la CNC. Además: [el servidor en una CM5](docs/tutorials/TUTORIAL_SERVER_ON_CM5_spa.md), desde una release, aún sin ejecutar en una CM5.
* Las guías comunes: [paneles y menús](docs/DOCKING.md), [contrato de ajustes y clientes](docs/CLIENT_SYNC.md), [códigos de error](docs/ERROR_CODES.md), [un solo lector de Gerber](docs/GERBER_MIGRATION.md), [datos comunes](docs/MATERIALS_DATA.md), [cadena de publicación y lecciones del CI](docs/RELEASE_CHAIN.md), [reglas de diseño](docs/DESIGN_RULES.md), [los cinco documentos de un repositorio](docs/DOCS_TEMPLATE.md), [el glosario](docs/GLOSSARY.md), [el proyecto `.eh3d`](docs/PROJECT_FILE.md) y [la familia PHOENIX](docs/PHOENIX_FAMILY.md).
* [Usar los crates compartidos desde otro repositorio](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/CONSUMING.md): las carpetas hermanas, la línea de ruta y versión, las etiquetas contra las que compila la CI y `min_common`.
* [Registro de cambios](CHANGELOG.md)
* [Alcance](docs/SCOPE.md): para qué sirve el programa, qué no hará y qué no decide nunca.
* [Requisitos](docs/REQUIREMENTS.md): el registro de capacidades, el estado de cada una y la prueba que la muestra.
* [Estado](docs/STATUS.md): qué existe, qué falta y qué sigue abierto.
* [Todavía no](docs/NOT_YET.md): buenas ideas que quedan fuera de esta versión.
* [Reglas para cambiar el repositorio](AGENTS.md): las reglas para quien cambie el repositorio.

## 🤝 Contribuir y comunidad

* Antes de una pull request ejecuta `python -I tools/ci_validate.py`, `python -I tools/check_links.py` y las pruebas de las herramientas: todo debe pasar. Consulta [CONTRIBUTING.md](CONTRIBUTING.md) y el [código de conducta](CODE_OF_CONDUCT.md).
* El README existe en ocho idiomas: un cambio en el texto se hace en los ocho archivos, y las dos imágenes se dibujan a partir de `docs/architecture.json` y `docs/structure.json` con `tools/make_architecture.py` y `tools/make_structure.py`.
* No describas como funcionando en una máquina lo que solo se ha probado en un ordenador: la matriz de capacidades dice cuál es cuál.
* Informa de una vulnerabilidad en privado: [SECURITY.md](SECURITY.md). Preguntas, ideas e informes: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCIA

Software: GPL-3.0-or-later. Véase [LICENSE](LICENSE). Los diseños de hardware de la suite usan CERN OHL-S.
