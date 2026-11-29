"""Carpetas del proyecto. Los scripts viven en STEP/scripts y escriben en:

    piezas/       biblioteca comun: un STEP por pieza (la leen todos los scripts)
    fuente/       ActuatorV3.STEP original
    actuadores/   hombro y codo, con y sin encoder (actuator_v3a30m.py)
    brazo/        brazo V3A 19:1, su actuador y la pinza
    legado/       versiones anteriores: V3A_salida, 30 y 30E

Cada carpeta de ensamblaje lleva su propia copia de las piezas que usa, para
que su macro de SolidWorks encuentre piezas\\ al lado.
"""
import shutil
import sys
from pathlib import Path

STEP = Path(__file__).resolve().parent.parent
SCRIPTS = STEP / "scripts"
PIEZAS = STEP / "piezas"
FUENTE = STEP / "fuente" / "ActuatorV3.STEP"
ACTUADORES = STEP / "actuadores"
BRAZO = STEP / "brazo"
LEGADO = STEP / "legado"


def original_step():
    """STEP original: el argumento de la linea de comandos o fuente/ActuatorV3.STEP."""
    return sys.argv[1] if len(sys.argv) > 1 else str(FUENTE)


def empaquetar(folder, names):
    """Copia a folder/piezas los STEP de la biblioteca en `names` y borra los que sobran."""
    dst = Path(folder) / "piezas"
    dst.mkdir(parents=True, exist_ok=True)
    names = set(names)
    for old in dst.glob("*.STEP"):
        if old.stem not in names:
            old.unlink()
    for n in sorted(names):
        shutil.copy2(PIEZAS / f"{n}.STEP", dst / f"{n}.STEP")
    print("escrito:", dst, f"({len(names)} piezas)")
