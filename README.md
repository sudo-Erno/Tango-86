# Humanoide – brazo V3A

Diseño del brazo del humanoide de tesis: actuador cicloidal V3A (19:1 y 30:1), bícep, antebrazo y pinza.
Las piezas se generan en Python con CadQuery y se exportan a STEP; dos macros de SolidWorks
convierten esos STEP en piezas `.SLDPRT` y ensamblajes `.SLDASM` nativos.

## Estructura

```
docs/                         documentación (guías de diseño, armado y ensayos)
STEP/
├─ piezas/*.STEP              una pieza por archivo (entrada de las macros)
├─ ensamblaje_sw/
│  ├─ colocaciones.csv        posición de cada instancia del brazo V3A
│  └─ colocaciones_v3a30.csv  posición de cada instancia del actuador 30:1
├─ ArmarBrazo_V3A.bas         macro: arma Brazo_V3A.SLDASM y subensamblajes
├─ ArmarActuador_V3A30.bas    macro: arma ActuadorV3A30.SLDASM
├─ BOM_*.csv                  listas de materiales
├─ *.py                       generadores CadQuery (piezas, STEP, BOM y colocaciones)
└─ *.STEP                     ensamblajes completos en un solo archivo (para ver sin SolidWorks)
```

La macro espera estar guardada en `STEP/`, junto a `piezas/` y `ensamblaje_sw/`: no mover esos archivos por separado.

## Generar SLDPRT y SLDASM en SolidWorks

1. Clonar o descargar el repo en la máquina Windows.
2. En SolidWorks: **Herramientas > Macro > Nueva** y guardarla como `STEP\ArmarBrazo_V3A.swp`.
3. En el editor VBA: **Archivo > Importar archivo** > `ArmarBrazo_V3A.bas`, borrar el módulo vacío que crea SolidWorks y ejecutar `main`.
4. Repetir con `ArmarActuador_V3A30.bas` (guardada como `STEP\ArmarActuador_V3A30.swp`) para el actuador 30:1.

Resultado en `STEP/ensamblaje_sw/`:

```
Brazo_V3A.SLDASM
├─ ActuadorHombro_V3A.SLDASM
├─ ActuadorCodo_V3A.SLDASM
└─ Pinza_V3A.SLDASM
ActuadorV3A30.SLDASM
piezas/*.SLDPRT
```

Volver a ejecutar una macro reemplaza los `.SLDASM` y conserva los `.SLDPRT` existentes.
Los archivos de SolidWorks generados no se versionan (ver `.gitignore`).

## Regenerar STEP, BOM y colocaciones (opcional)

Solo hace falta si se cambian cotas. Requiere Python 3.10+ y CadQuery:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd STEP
```

Orden de ejecución y detalle de cada script en [docs/guia-scripts-python-v3a.md](docs/guia-scripts-python-v3a.md).

## Documentación

| Guía | Contenido |
| --- | --- |
| [asimov-humanoid-thesis-guide.md](docs/asimov-humanoid-thesis-guide.md) | Investigación inicial y arquitectura de referencia (Asimov) |
| [guia-v3-pruebas-y-diseno-brazo.md](docs/guia-v3-pruebas-y-diseno-brazo.md) | Ensayos del reductor V3 y esquema del brazo |
| [guia-v3a-componentes-ensamble-ensayos.md](docs/guia-v3a-componentes-ensamble-ensayos.md) | Actuador V3A: componentes, ensamble y ensayos |
| [guia-v3a30.md](docs/guia-v3a30.md) | Actuador V3A 30:1 |
| [guia-brazo-v3a-armado.md](docs/guia-brazo-v3a-armado.md) | Brazo V3A: lista de materiales y armado |
| [guia-v3a30e.md](guia-v3a30e.md) | Actuadores 30:1 con encoder (hombro y codo): diseño, armado y verificaciones |
| [guia-impresion-compras-30e.md](docs/guia-impresion-compras-30e.md) | Actuadores 30E: piezas a imprimir y componentes a comprar |
| [guia-brazo-6dof.md](docs/guia-brazo-6dof.md) | Cómo llevar el brazo a 6 DOF: cadena, actuadores, CAD por hacer y plan |
| [guia-scripts-python-v3a.md](docs/guia-scripts-python-v3a.md) | Scripts Python y ensamblaje nativo de SolidWorks |
| [codex-solidworks-integraciones.md](docs/codex-solidworks-integraciones.md) | Integraciones MCP con SolidWorks |
