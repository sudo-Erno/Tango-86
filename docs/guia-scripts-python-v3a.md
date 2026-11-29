# Scripts Python del brazo V3A

Los archivos `.py` de `STEP/scripts/` son **modelos CAD escritos como código**. Cada pieza se define con cotas en variables de Python usando la librería [CadQuery](https://cadquery.readthedocs.io). Al correr un script se construye la geometría, se verifican interferencias y se escriben archivos `.STEP` que se abren en SolidWorks, FreeCAD o cualquier visor.

**La fuente de verdad son los `.py`; los `.STEP` son el resultado.** Si cambiás una cota y volvés a correr los scripts, se regeneran todas las piezas, los ensamblajes y las listas de materiales.

Unidades: mm. Eje Z = eje del actuador; z = 24 es la cara superior del `Stator`, igual que en el ensamblaje original `ActuatorV3`.

## Dónde escriben

Los scripts viven en `STEP/scripts/` y las rutas salen de `rutas.py`, así que se pueden correr desde cualquier carpeta:

| Carpeta | Qué hay | Quién la escribe |
| --- | --- | --- |
| `STEP/fuente/` | `ActuatorV3.STEP`, la exportación original de SolidWorks | nadie (entrada) |
| `STEP/piezas/` | Biblioteca: una pieza por STEP. Todos los scripts la leen | todos |
| `STEP/brazo/` | Brazo V3A 19:1, su actuador y la pinza, con su macro y copia de piezas | `exportar_piezas_v3a`, `pinza_v3a`, `exportar_brazo_v3a`, `exportar_ensamblaje_sw` |
| `STEP/actuadores/` | Hombro y codo 30:1, con y sin encoder | `actuator_v3a30m` |
| `STEP/legado/` | `V3A_salida/`, `30/` y `30E/`: versiones anteriores | `actuator_v3a_salida`, `actuator_v3a30`, `actuator_v3a30e` |

Cada carpeta de ensamblaje lleva una copia de las piezas que usa en su propio `piezas/` (la hace `rutas.empaquetar`), para que su macro de SolidWorks la encuentre al lado.

## Qué hace cada archivo

Hay dos tipos de archivo: **módulos** que definen piezas y **exportadores** que las combinan y escriben los STEP. Los exportadores importan a los módulos.

```
actuator_v3a_salida.py ─┐  piezas nuevas del actuador + bícep, antebrazo, soporte de banco
pinza_v3a.py ───────────┤  pinza piñón-cremallera + servo
accesorios_v3a.py ──────┤  motor, tapa de motor, canales de cable
                        ▼
exportar_piezas_v3a.py      actuador solo  → piezas/*.STEP, brazo/ActuatorV3A_Completo.STEP, BOM
exportar_brazo_v3a.py       brazo completo → brazo/Brazo_V3A.STEP, brazo/BOM_Brazo_V3A.csv
exportar_ensamblaje_sw.py   brazo          → brazo/ensamblaje_sw/colocaciones.csv y brazo/piezas/
exportar_tornillos_brazo.py tornillos M4 largos y M4x16 sueltos → piezas/

actuator_v3a30.py           reductor 30:1        → legado/30/
actuator_v3a30e.py          30:1 encoder lateral → legado/30E/
actuator_v3a30m.py          30:1 vigente         → actuadores/Hombro|Codo/ConEncoder|SinEncoder/
probeta_ajustes_v3a.py      probetas de ajuste   → piezas/Probeta*.STEP
presupuesto_7dof.py, presupuesto_6dof.py   masas y torques (solo imprimen)
```

| Archivo | Qué define o genera |
| --- | --- |
| `actuator_v3a_salida.py` | Todas las cotas del actuador arriba del archivo: rodamiento 6806, nervio, brida, orejas, bícep y soporte de banco. Tiene una función por pieza (`make_housing()`, `make_flange()`, `make_bicep()`…). Corrido solo, revisa interferencias contra las piezas originales que se conservan. |
| `pinza_v3a.py` | Pinza completa. Genera sus piezas en `piezas/`, y `Pinza_V3A.STEP` y `BOM_Pinza_V3A.csv` en `brazo/`. Las medidas del servo MG996R son nominales de catálogo: medí tu servo y corregí las constantes `SERVO_*`. |
| `accesorios_v3a.py` | Envolvente del motor NEMA 17, tapa de motor y tapas de los canales de cables. Solo define piezas; las coloca `exportar_brazo_v3a.py`. |
| `exportar_piezas_v3a.py` | Lee `fuente/ActuatorV3.STEP` (tu exportación original de SolidWorks), conserva `Stator`, discos cicloidales, leva y rodamientos, agrega las piezas nuevas y la tornillería, y verifica que nada choque. Escribe una pieza por archivo en `piezas/`, y `ActuatorV3A_Completo.STEP` y `BOM_ActuatorV3A.csv` en `brazo/`. |
| `exportar_brazo_v3a.py` | Arma dos actuadores (hombro y codo), bícep, antebrazo y pinza. Revisa interferencias de todo contra todo y escribe `brazo/Brazo_V3A.STEP` y `brazo/BOM_Brazo_V3A.csv`. |
| `exportar_ensamblaje_sw.py` | Escribe `brazo/ensamblaje_sw/colocaciones.csv` con la posición de cada instancia dentro de su subensamblaje y copia a `brazo/piezas/` las piezas que usa. Lo usa la macro `brazo/ArmarBrazo_V3A.bas` para armar el ensamblaje nativo de SolidWorks. |
| `exportar_tornillos_brazo.py` | Escribe en `piezas/` los tornillos M4 de oreja largos y el M4×16 de la brida. |
| `rutas.py` | Carpetas del proyecto y `empaquetar()`, que copia a cada carpeta de ensamblaje las piezas que usa. |
| `actuator_v3a30m.py` | Actuadores vigentes. Ver [guia-v3a30m.md](guia-v3a30m.md). |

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

En este orden (los que leen el STEP original lo toman de `STEP/fuente/`; otro STEP se pasa como argumento):

```bash
cd ~/humanoid/STEP/scripts

$PY exportar_piezas_v3a.py        # 1. actuador y piezas sueltas
$PY pinza_v3a.py                  # 2. pinza
$PY exportar_tornillos_brazo.py   #    tornillos del brazo
$PY exportar_brazo_v3a.py         # 3. brazo completo
$PY exportar_ensamblaje_sw.py     # 4. CSV y piezas para la macro de SolidWorks
$PY actuator_v3a30.py             # 5. 30:1 (sus piezas las usan los siguientes)
$PY actuator_v3a30e.py            # 6. 30E (idem)
$PY actuator_v3a30m.py            # 7. actuadores vigentes
```

El orden importa:

- `STEP/fuente/ActuatorV3.STEP` tiene que existir: de ahí salen las piezas originales que se conservan.
- El paso 3 usa los STEP que genera el paso 2.
- El paso 4 exige que ya existan todos los `piezas/*.STEP`; si falta alguno, se detiene y lo avisa.
- Los pasos 5 a 7 se apoyan cada uno en las piezas del anterior.

Para revisar solo las piezas nuevas del actuador contra el original, (escribe sus STEP de control en `legado/V3A_salida/`):

```bash
$PY actuator_v3a_salida.py ../fuente/ActuatorV3.STEP
```

### Cómo leer la salida

Cada script imprime lo que verificó. Una corrida correcta del brazo termina así:

```
  brazo sin interferencias
  envolvente: 310 x 496 x 187 mm
escrito: .../STEP/brazo/Brazo_V3A.STEP (41 piezas, 150 instancias)
escrito: .../STEP/brazo/BOM_Brazo_V3A.csv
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

`Brazo_V3A.STEP` es un solo archivo: si lo abrís en SolidWorks y editás una pieza, el resto no se entera. Para tener un `.SLDASM` que referencie un `.SLDPRT` por pieza está la macro `STEP/brazo/ArmarBrazo_V3A.bas`.

Arma esta estructura en `STEP/brazo/ensamblaje_sw/`:

```
Brazo_V3A.SLDASM               soporte, bícep, antebrazo, canales, tornillos M4x16
├─ ActuadorHombro_V3A.SLDASM   44 componentes
├─ ActuadorCodo_V3A.SLDASM     44 componentes
└─ Pinza_V3A.SLDASM            45 componentes
piezas/*.SLDPRT                una pieza por archivo
```

### Pasos

1. Corré los cuatro scripts (sección anterior).
2. Copiá la carpeta `STEP/brazo/` completa a la computadora con SolidWorks, con `piezas/` y `ensamblaje_sw/`.
3. En SolidWorks: **Herramientas > Macro > Nueva** y guardala como `STEP\brazo\ArmarBrazo_V3A.swp`.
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
