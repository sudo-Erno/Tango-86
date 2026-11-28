# Scripts Python del brazo V3A

Los archivos `.py` de `STEP/` son **modelos CAD escritos como código**. Cada pieza se define con cotas en variables de Python usando la librería [CadQuery](https://cadquery.readthedocs.io). Al correr un script se construye la geometría, se verifican interferencias y se escriben archivos `.STEP` que se abren en SolidWorks, FreeCAD o cualquier visor.

**La fuente de verdad son los `.py`; los `.STEP` son el resultado.** Si cambiás una cota y volvés a correr los scripts, se regeneran todas las piezas, los ensamblajes y las listas de materiales.

Unidades: mm. Eje Z = eje del actuador; z = 24 es la cara superior del `Stator`, igual que en el ensamblaje original `ActuatorV3`.

## Qué hace cada archivo

Hay dos tipos de archivo: **módulos** que definen piezas y **exportadores** que las combinan y escriben los STEP. Los exportadores importan a los módulos.

```
actuator_v3a_salida.py ─┐  piezas nuevas del actuador + bícep, antebrazo, soporte de banco
pinza_v3a.py ───────────┤  pinza piñón-cremallera + servo
accesorios_v3a.py ──────┤  motor, tapa de motor, canales de cable
                        ▼
exportar_piezas_v3a.py      actuador solo  → piezas/*.STEP, ActuatorV3A_Completo.STEP, BOM
exportar_brazo_v3a.py       brazo completo → Brazo_V3A.STEP, BOM_Brazo_V3A.csv
exportar_ensamblaje_sw.py   brazo          → ensamblaje_sw/colocaciones.csv (macro de SolidWorks)
exportar_tornillos_brazo.py tornillos M4 largos y M4x16 sueltos → piezas/
```

| Archivo | Qué define o genera |
| --- | --- |
| `actuator_v3a_salida.py` | Todas las cotas del actuador arriba del archivo: rodamiento 6806, nervio, brida, orejas, bícep y soporte de banco. Tiene una función por pieza (`make_housing()`, `make_flange()`, `make_bicep()`…). Corrido solo, revisa interferencias contra las piezas originales que se conservan. |
| `pinza_v3a.py` | Pinza completa. Genera sus piezas en `piezas/`, `Pinza_V3A.STEP` y `BOM_Pinza_V3A.csv`. Las medidas del servo MG996R son nominales de catálogo: medí tu servo y corregí las constantes `SERVO_*`. |
| `accesorios_v3a.py` | Envolvente del motor NEMA 17, tapa de motor y tapas de los canales de cables. Solo define piezas; las coloca `exportar_brazo_v3a.py`. |
| `exportar_piezas_v3a.py` | Lee `ActuatorV3.STEP` (tu exportación original de SolidWorks), conserva `Stator`, discos cicloidales, leva y rodamientos, agrega las piezas nuevas y la tornillería, y verifica que nada choque. Escribe una pieza por archivo en `piezas/`, `ActuatorV3A_Completo.STEP` y `BOM_ActuatorV3A.csv`. |
| `exportar_brazo_v3a.py` | Arma dos actuadores (hombro y codo), bícep, antebrazo y pinza. Revisa interferencias de todo contra todo y escribe `Brazo_V3A.STEP` y `BOM_Brazo_V3A.csv`. |
| `exportar_ensamblaje_sw.py` | Escribe `ensamblaje_sw/colocaciones.csv` con la posición de cada instancia dentro de su subensamblaje. Lo usa la macro `ArmarBrazo_V3A.bas` para armar el ensamblaje nativo de SolidWorks. |
| `exportar_tornillos_brazo.py` | Escribe en `piezas/` los tornillos M4 de oreja largos y el M4×16 de la brida. |

## Instalación

Hace falta Python 3.10 o posterior y CadQuery.

**En la máquina Linux** ya existe un entorno con CadQuery 2.8 (el del proyecto CookieBot):

```bash
PY=/home/erno/CookieBot/.venv/bin/python
```

**En Windows o en un entorno nuevo:**

```bash
python -m venv .venv
.venv\Scripts\activate            # en Linux: source .venv/bin/activate
pip install cadquery
```

Con el entorno activado, reemplazá `$PY` por `python` en los comandos de abajo.

## Cómo correrlos

Desde la carpeta `STEP/`, en este orden:

```bash
cd ~/humanoid/STEP

$PY exportar_piezas_v3a.py ActuatorV3.STEP      # 1. actuador y piezas sueltas
$PY pinza_v3a.py                                 # 2. pinza
$PY exportar_brazo_v3a.py ActuatorV3.STEP       # 3. brazo completo
$PY exportar_ensamblaje_sw.py ActuatorV3.STEP   # 4. CSV para la macro de SolidWorks
```

El orden importa:

- `ActuatorV3.STEP` tiene que estar en `STEP/`: de ahí salen las piezas originales que se conservan.
- El paso 3 usa los STEP que genera el paso 2.
- El paso 4 exige que ya existan todos los `piezas/*.STEP`; si falta alguno, se detiene y lo avisa.

Para revisar solo las piezas nuevas del actuador contra el original, sin exportar nada:

```bash
$PY actuator_v3a_salida.py ActuatorV3.STEP
```

### Cómo leer la salida

Cada script imprime lo que verificó. Una corrida correcta del brazo termina así:

```
  brazo sin interferencias
  envolvente: 310 x 496 x 187 mm
escrito: Brazo_V3A.STEP (41 piezas, 150 instancias)
escrito: BOM_Brazo_V3A.csv
```

- `INTERFERENCIA X / Y: n mm3`: dos piezas se superponen. Corregí la cota antes de imprimir.
- `contactos sin juego tornillo/agujero`: tornillos en agujeros de su mismo diámetro nominal. Es esperable porque la rosca no está modelada.
- `NO COINCIDE` (en `exportar_piezas_v3a.py`): una pieza original no cayó donde estaba en `ActuatorV3.STEP`. Revisá que el STEP original no haya cambiado.

## Cómo cambiar una pieza

1. Abrí el módulo y buscá la constante. Todas están al principio del archivo y comentadas. Ejemplos en `actuator_v3a_salida.py`:

   | Constante | Qué controla |
   | --- | --- |
   | `FIT = 0.1` | Juego de impresión de asientos de rodamiento y ejes |
   | `FLANGE_D = 62.0` | Diámetro de la brida de salida |
   | `RIB_T = 3.0` | Espesor del nervio entre rodamientos (y alto del separador) |
   | `HOUSING_BODY_D = 54.0` | Diámetro exterior del alojamiento de rodamientos |
   | `BICEP_L = 200.0` | Distancia entre ejes hombro–codo |

2. Corré los pasos 1 a 4.
3. Mirá la salida: sin interferencias nuevas.
4. Si usás el ensamblaje de SolidWorks, actualizalo (ver abajo).

Muchas cotas dependen de otras. Por ejemplo, `Z_HOUSING_TOP` se calcula a partir del ancho del rodamiento y del nervio. Cambiá las constantes de diseño, no las derivadas de la sección `Cotas derivadas`.

## Ensamblaje nativo de SolidWorks

`Brazo_V3A.STEP` es un solo archivo: si lo abrís en SolidWorks y editás una pieza, el resto no se entera. Para tener un `.SLDASM` que referencie un `.SLDPRT` por pieza está la macro `STEP/ArmarBrazo_V3A.bas`.

Arma esta estructura en `STEP/ensamblaje_sw/`:

```
Brazo_V3A.SLDASM               soporte, bícep, antebrazo, canales, tornillos M4x16
├─ ActuadorHombro_V3A.SLDASM   44 componentes
├─ ActuadorCodo_V3A.SLDASM     44 componentes
└─ Pinza_V3A.SLDASM            45 componentes
piezas/*.SLDPRT                una pieza por archivo
```

### Pasos

1. Corré los cuatro scripts (sección anterior).
2. Copiá la carpeta `STEP/` completa a la computadora con SolidWorks, con `piezas/` y `ensamblaje_sw/`.
3. En SolidWorks: **Herramientas > Macro > Nueva** y guardala como `STEP\ArmarBrazo_V3A.swp`.
4. En el editor VBA: **Archivo > Importar archivo > `ArmarBrazo_V3A.bas`**. Borrá el módulo vacío que crea SolidWorks.
5. Ejecutá `main`.

La macro convierte cada `piezas\X.STEP` en `ensamblaje_sw\piezas\X.SLDPRT` **solo si ese SLDPRT no existe todavía**. Después arma los cuatro ensamblajes con cada componente fijo en su posición.

### Usar tus piezas originales

Antes de correr la macro, copiá tus `Stator.SLDPRT`, `CycloidalGear.SLDPRT` y rodamientos a `ensamblaje_sw\piezas\` con esos mismos nombres. La macro los usa tal cual. Sus orígenes coinciden con los de los STEP, así que caen en su lugar.

### Volver a correr la macro

- Reemplaza los cuatro `.SLDASM`, pidiendo confirmación antes. Los cambios hechos a mano en esos ensamblajes se pierden.
- No toca los `.SLDPRT` existentes. Para que una pieza tome la geometría nueva generada por Python, borrá su `.SLDPRT` antes de correr la macro, o actualizala desde el STEP si tenés 3D Interconnect activo.

### Limitaciones

- Las piezas importadas de STEP **no tienen árbol de operaciones**: son un sólido sin historial. Podés agregarles operaciones encima (cortes, extrusiones) o usar **Mover cara**, y el ensamblaje se actualiza. Si 3D Interconnect está activo, rompé el vínculo con el STEP para editar libremente.
- Los componentes quedan **fijos, sin relaciones de posición**. Si una pieza cambia de tamaño, las demás no se acomodan solas.
- La macro todavía no se probó en SolidWorks.

## Dos caminos de edición

| Cambio | Dónde hacerlo | Ventaja | Cuidado |
| --- | --- | --- | --- |
| Cotas, ajustes, tamaños | En el `.py` | Paramétrico, revisa interferencias y actualiza el BOM | Hay que regenerar y actualizar el SLDPRT |
| Retoques puntuales | En el `.SLDPRT` | Rápido, visual | Se pierde si regenerás esa pieza desde Python |

No mezcles los dos en la misma pieza: elegí una fuente de verdad por pieza.

## Ver los STEP sin SolidWorks

- [FreeCAD](https://www.freecad.org): abre STEP con estructura de ensamblaje.
- [3dviewer.net](https://3dviewer.net): visor web; arrastrá el archivo.
