"""Brazo V3A como ensamblaje nativo de SolidWorks (SLDASM que referencia SLDPRT).

Genera, en STEP/brazo/:
    ensamblaje_sw/colocaciones.csv   colocacion de cada instancia en su ensamblaje
    piezas/                          copia de las piezas de la biblioteca que usa la macro

La macro ArmarBrazo_V3A.bas lee ese archivo en SolidWorks, convierte cada
piezas/<Pieza>.STEP en ensamblaje_sw/piezas/<Pieza>.SLDPRT (solo si no existe)
y arma los ensamblajes:
    ActuadorHombro_V3A.SLDASM, ActuadorCodo_V3A.SLDASM, Pinza_V3A.SLDASM
    Brazo_V3A.SLDASM   soporte, bicep, antebrazo, tornillos de eslabon y los tres anteriores

Uso:
    python exportar_ensamblaje_sw.py            (lee ../fuente/ActuatorV3.STEP; otro STEP como argumento)

Formato de la matriz: el de MathTransform.ArrayData de SolidWorks. r0..r2 es la
imagen del eje X, r3..r5 la del Y y r6..r8 la del Z; la traslacion va en mm.
"""
import csv
import sys

import cadquery as cq

import actuator_v3a_salida as a
import exportar_brazo_v3a as b
import rutas as R

TOP = "Brazo_V3A"
# prefijo de instancia -> (subensamblaje, indice del marco en frames())
SUBASSEMBLIES = {"Hombro_": ("ActuadorHombro_V3A", 0), "Codo_": ("ActuadorCodo_V3A", 2),
                 "Pinza_": ("Pinza_V3A", 4)}
TOP_PARTS = ("Screw_M4x16_ISO4762",)   # tornillos del eslabon: unen la brida con bicep o antebrazo


def array_data(loc):
    """Location -> 9 cosenos (imagenes de X, Y, Z) y traslacion en mm."""
    t = loc.wrapped.Transformation()
    if abs(t.ScaleFactor() - 1.0) > 1e-9 or t.IsNegative():
        raise ValueError("colocacion con escala o simetria")
    v = t.Value
    rot = [v(r, c) for c in (1, 2, 3) for r in (1, 2, 3)]
    return rot + [v(1, 4), v(2, 4), v(3, 4)]


def same(l1, l2, tol=1e-6):
    return all(abs(x - y) < tol for x, y in zip(array_data(l1), array_data(l2)))


def group(inst, frames):
    """Reparte las instancias en subensamblajes, en coordenadas de cada uno."""
    rows = []
    for name, part, loc in inst:
        prefix = next((p for p in SUBASSEMBLIES if name.startswith(p)), None)
        if prefix is None or part in TOP_PARTS:
            rows.append((TOP, name, part, "pieza", loc))
            continue
        asm, k = SUBASSEMBLIES[prefix]
        rows.append((asm, name[len(prefix):], part, "pieza", frames[k].inverse * loc))
    rows.sort(key=lambda r: r[0] == TOP)          # subensamblajes antes que el brazo
    rows += [(TOP, f"{asm}-1", asm, "ensamblaje", frames[k]) for asm, k in SUBASSEMBLIES.values()]
    return rows


def main(original_step):
    out_dir = R.BRAZO
    parts, inst = b.build(original_step)
    frames = b.frames(a.build()["OutputFlange_V3A"][1])
    rows = group(inst, frames)

    # cada instancia del brazo aparece una sola vez, en el lugar del STEP
    if sum(r[3] == "pieza" for r in rows) != len(inst):
        raise ValueError("instancias perdidas o repetidas al agrupar")
    sub_frame = {asm: frames[k] for asm, k in SUBASSEMBLIES.values()}
    placed = {}
    for asm, name, part, kind, loc in rows:
        if kind == "pieza":
            placed.setdefault(part, []).append(sub_frame.get(asm, cq.Location()) * loc)
    for name, part, loc in inst:
        if not any(same(loc, l) for l in placed[part]):
            raise ValueError(f"{name} no queda en su lugar")
    missing = {r[2] for r in rows if r[3] == "pieza"} - {p for p in parts}
    if missing or any(not (R.PIEZAS / f"{p}.STEP").exists() for p in parts):
        raise ValueError(f"faltan STEP de piezas: {missing}; correr exportar_brazo_v3a.py primero")

    sw_dir = out_dir / "ensamblaje_sw"
    sw_dir.mkdir(exist_ok=True)
    with open(sw_dir / "colocaciones.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ensamblaje", "Instancia", "Componente", "Tipo"]
                   + [f"r{i}" for i in range(9)] + ["tx_mm", "ty_mm", "tz_mm"])
        for asm, name, part, kind, loc in rows:
            w.writerow([asm, name, part, kind] + [f"{x:.12g}" for x in array_data(loc)])
    count = {}
    for asm, *_ in rows:
        count[asm] = count.get(asm, 0) + 1
    for asm, n in count.items():
        print(f"  {asm}: {n} componentes")
    print("escrito:", sw_dir / "colocaciones.csv", f"({len(rows)} filas, {len(parts)} piezas)")
    R.empaquetar(out_dir, {r[2] for r in rows if r[3] == "pieza"})


if __name__ == "__main__":
    main(R.original_step())
