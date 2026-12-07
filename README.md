# Humanoide – brazo V3A

Diseño del brazo del humanoide de tesis: actuador cicloidal V3A (19:1 y 30:1, con y sin encoder), bícep, antebrazo y pinza.
Las piezas se generan en Python con CadQuery y se exportan a STEP; macros de SolidWorks
convierten esos STEP en piezas `.SLDPRT` y ensamblajes `.SLDASM` nativos.

## Estructura

```
README.md · requirements.txt
docs/                     guías de diseño, armado y ensayos
STL/                      piezas para imprimir de los actuadores 30:1, con y sin encoder
STEP/
├─ actuadores/            actuadores 30:1 vigentes: Hombro/ y Codo/, cada uno ConEncoder/ y SinEncoder/
├─ brazo/                 brazo V3A completo (actuadores 19:1 y pinza)
├─ piezas/                biblioteca: una pieza por STEP, la leen todos los scripts
├─ fuente/                ActuatorV3.STEP original (entrada de los scripts)
├─ scripts/               generadores CadQuery (.py) y plantilla de macro
└─ legado/                versiones anteriores, como referencia: V3A_salida, 30 y 30E
```

Cada carpeta de ensamblaje (`actuadores/<Articulación>/<Variante>/`, `brazo/`, `legado/30/`, `legado/30E/`) se arma sola:

```
<carpeta>/
├─ <Ensamblaje>.STEP        ensamblaje en un solo archivo (para ver sin SolidWorks)
├─ BOM*.csv                 lista de materiales
├─ Armar*.bas               macro de SolidWorks
├─ piezas/*.STEP            copia de las piezas que usa
└─ ensamblaje_sw/*.csv      colocación de cada instancia (la lee la macro)
```

No muevas la macro fuera de su carpeta: busca `piezas\` y `ensamblaje_sw\` al lado de ella.

Los archivos para impresión están en [STL/](STL/README.md), separados por hombro/codo
y con/sin encoder, con cantidades por actuador, probetas de ajuste y verificaciones
de malla. Se exportan con `STEP/scripts/exportar_stl_actuadores.py` a partir de los
STEP vigentes; la guía incluye los comandos y las consideraciones para una Ender-3
de 220 × 220 × 250 mm.

## Generar SLDPRT y SLDASM en SolidWorks

1. Clonar o descargar el repo en la máquina Windows.
2. En SolidWorks: **Herramientas > Macro > Nueva** y guardarla en la carpeta del ensamblaje, por ejemplo `STEP\actuadores\Hombro\ConEncoder\ArmarActuador.swp` o `STEP\brazo\ArmarBrazo_V3A.swp`.
3. En el editor VBA: **Archivo > Importar archivo** > el `.bas` de esa carpeta, borrar el módulo vacío que crea SolidWorks y ejecutar `main`.

La macro deja los `.SLDPRT` en `ensamblaje_sw/piezas/` y los `.SLDASM` en `ensamblaje_sw/` de esa carpeta. Para el brazo:

```
STEP/brazo/ensamblaje_sw/
├─ Brazo_V3A.SLDASM
├─ ActuadorHombro_V3A.SLDASM
├─ ActuadorCodo_V3A.SLDASM
├─ Pinza_V3A.SLDASM
└─ piezas/*.SLDPRT
```

Volver a ejecutar una macro reemplaza los `.SLDASM` y conserva los `.SLDPRT` existentes.
Cada carpeta convierte sus propios SLDPRT: un cambio hecho en SolidWorks no pasa a las otras carpetas.
Los archivos de SolidWorks generados no se versionan (ver `.gitignore`).

## Regenerar STEP, BOM y colocaciones (opcional)

Solo hace falta si se cambian cotas. Requiere Python 3.10+ y CadQuery:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd STEP/scripts
python actuator_v3a30m.py       # por ejemplo: regenera STEP/actuadores/
```

Los scripts leen `STEP/fuente/ActuatorV3.STEP` y escriben en las carpetas de arriba, desde cualquier directorio.

Orden de ejecución y detalle de cada script en [docs/guia-scripts-python-v3a.md](docs/guia-scripts-python-v3a.md).

## Documentación

| Guía | Contenido |
| --- | --- |
| [asimov-humanoid-thesis-guide.md](docs/asimov-humanoid-thesis-guide.md) | Investigación inicial y arquitectura de referencia (Asimov) |
| [guia-v3-pruebas-y-diseno-brazo.md](docs/guia-v3-pruebas-y-diseno-brazo.md) | Ensayos del reductor V3 y esquema del brazo |
| [guia-v3a-componentes-ensamble-ensayos.md](docs/guia-v3a-componentes-ensamble-ensayos.md) | Actuador V3A: componentes, ensamble y ensayos |
| [guia-v3a30.md](docs/guia-v3a30.md) | Actuador V3A 30:1 (legado) |
| [guia-brazo-v3a-armado.md](docs/guia-brazo-v3a-armado.md) | Brazo V3A: lista de materiales y armado |
| [guia-v3a30e.md](docs/guia-v3a30e.md) | Actuadores 30:1 con encoder lateral (legado): diseño, armado y verificaciones; el reductor y los pines de salida siguen vigentes |
| [guia-impresion-compras-30e.md](docs/guia-impresion-compras-30e.md) | Actuadores 30E: piezas a imprimir y componentes a comprar (legado) |
| [guia-v3a30m.md](docs/guia-v3a30m.md) | Actuadores 30:1 con encoder en la cola del motor; carpetas por actuador |
| [guia-brazo-6dof.md](docs/guia-brazo-6dof.md) | Cómo llevar el brazo a 6 DOF: cadena, actuadores, CAD por hacer y plan |
| [guia-scripts-python-v3a.md](docs/guia-scripts-python-v3a.md) | Scripts Python y ensamblaje nativo de SolidWorks |
| [codex-solidworks-integraciones.md](docs/codex-solidworks-integraciones.md) | Integraciones MCP con SolidWorks |
