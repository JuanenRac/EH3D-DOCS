# Tutorial: del diseño a la fábrica y vuelta

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

Tomas un producto inventado, un pequeño panel indicador, metes en un archivo `.eh3d` lo que necesita una fábrica, haces el paquete firmado, haces de fábrica e importas lo que vuelve. Lee antes la [guía de fabricación](../guides/FABRICATION_spa.md).

**Qué se ha comprobado:** los pasos se ejecutaron en un ordenador con `eh3d-project` compilado desde la rama principal de EH3D-COMMON, sobre el ejemplo de la carpeta [fabrication_example](fabrication_example/), y `validate.py` de EH3D-SPEC acepta los tres paquetes que hay en ella. **No participó ninguna fábrica, chip, programador ni instrumento. El lote que vuelve es inventado.** La imagen de firmware no es un programa.

## Antes de empezar

Necesitas git, Rust y Python 3.12 o posterior. La última release de EH3D-COMMON puede ser más antigua que estas órdenes, así que compila el programa desde la rama principal:

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

El programa queda en `EH3D-COMMON/target/release` (o en tu carpeta target compartida). Copia las carpetas `code`, `firmware`, `assembly`, `test`, `product` y `factory` de `fabrication_example` a una carpeta nueva y vacía junto a `EH3D-SPEC`, y trabaja ahí. Las claves y paquetes que hagas quedan en esa carpeta; no publiques los archivos `.key`.

## 1. Crear el proyecto

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

`validate` termina sin errores. `list` muestra las cinco ramas. Mira `firmware/firmware.json`: nombra la imagen con su tamaño y SHA-256, y su paso `fuse` está marcado como irreversible, así que un programa que grabe chips tiene que preguntar a una persona en cada unidad.

## 2. Hacer el paquete para la fábrica

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` pide una contraseña para la clave. El primer `export` solo muestra los archivos que saldrían y termina con código 3; no escribe nada. Lee la lista: el perfil `ems` toma `firmware`, `assembly`, `test` y `product`, y no `code`. Avisa de que `example-bootloader` es copyleft: si debes ofrecer sus fuentes lo decides tú. Envía `factory.eh3d` a la fábrica y `owner.key.pub` por otra vía.

## 3. En la fábrica

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

La fábrica comprueba primero tu firma y después saca las imágenes y el plan de pruebas. Escribe el identificador que `info` muestra entre paréntesis en la primera línea en `factory/lots/lot-001/lot.json`, en lugar de `@PROJECT_ID@`. `units.jsonl` e `issues.jsonl` tienen los resultados inventados: una unidad pasa y otra falla.

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

La fábrica firma con su propia clave y devuelve `return.eh3d` y `factory.key.pub`. La devolución lleva `production` y nada de tu diseño.

## 4. Importar los resultados

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

La primera orden muestra el lote, sus unidades, la firma y la nota del defecto, y termina con código 3. La segunda importa. Sin `--pubkey` no se importa nada. No uses `--accept-unsigned` con resultados reales. Importar quita una firma del proyecto, así que vuelve a firmarlo.

## Lo mismo con una ventana o un servidor

En EH3D-STUDIO, con `fabrication_enabled` encendido en EH3D-SERVER, abre **Diseño y fábrica** y la tarjeta **Fabricación**: elige el archivo de un proyecto, edita las ramas y exporta el paquete. Studio guarda la petición del servidor como `prepare.json` y la firmas en tu ordenador:

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

Después devuelves `sign.json` a Studio y descarga el paquete firmado. Mira [firmar un paquete preparado](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md). Sin servidor, EH3D-SUITE-LAUNCHER hace lo mismo con su ventana o su línea de órdenes (no edita las ramas):

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## Lo que esto no demuestra

Un archivo válido no es un buen producto. Las comprobaciones demuestran que los archivos llegaron como se escribieron y que se firmaron con la clave que diste. Nada de esto graba un chip ni aplica un límite del plan de pruebas. Un ejemplo real con firmware, aún sin probar en placa, es el [piloto de EH3D-NODE-BUNGARD](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_spa.md).
