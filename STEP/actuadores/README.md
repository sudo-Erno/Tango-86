# Actuadores del brazo

Una carpeta por articulación y por variante. Cada una se arma sola: tiene el actuador completo en un STEP, una pieza por archivo, la lista de materiales y la macro de SolidWorks.

| Carpeta | Actuador | Encoder | Va montado en |
|---|---|---|---|
| [Hombro/ConEncoder](Hombro/ConEncoder/LEEME.md) | `ActuadorHombro30M_V3A` | MT6701 en la cola del motor + Hall de cero | Soporte de banco (placa de 6 mm) |
| [Hombro/SinEncoder](Hombro/SinEncoder/LEEME.md) | `ActuadorHombro30_V3A` | No (cuenta pasos) | Soporte de banco (placa de 6 mm) |
| [Codo/ConEncoder](Codo/ConEncoder/LEEME.md) | `ActuadorCodo30M_V3A` | MT6701 en la cola del motor + Hall de cero | Bícep (placa de 8 mm) |
| [Codo/SinEncoder](Codo/SinEncoder/LEEME.md) | `ActuadorCodo30_V3A` | No (cuenta pasos) | Bícep (placa de 8 mm) |

Las cuatro usan el mismo reductor 30:1 con pines de salida de acero. Entre hombro y codo solo cambian los 4 tornillos de las orejas y hacia dónde mira la abrazadera de la tapa del motor.

Contenido de cada carpeta:

```
<Articulación>/<Variante>/
├─ <Actuador>.STEP              actuador armado (para ver sin SolidWorks)
├─ LEEME.md                     qué imprimir, qué comprar y cómo armar el SLDASM
├─ BOM.csv                      lista de materiales
├─ ArmarActuador.bas            macro de SolidWorks
├─ piezas/*.STEP                una pieza por archivo
└─ ensamblaje_sw/colocaciones.csv
```

Todo lo de estas carpetas lo genera `STEP/scripts/actuator_v3a30m.py` (no editar a mano). Para regenerar:

```bash
python STEP/scripts/actuator_v3a30m.py      # lee STEP/fuente/ActuatorV3.STEP
```

Diseño y armado: [guia-v3a30m.md](../../docs/guia-v3a30m.md) (con encoder) y [guia-v3a30e.md](../../docs/guia-v3a30e.md) (reductor y pines de salida, común a las dos).

**SolidWorks:** cada carpeta convierte sus propios SLDPRT. Si modificás una pieza en SolidWorks, el cambio no pasa a las otras carpetas; para cambios de diseño, editá los scripts y regenerá.
