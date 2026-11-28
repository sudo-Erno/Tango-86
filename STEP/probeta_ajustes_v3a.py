"""Probetas de ajuste para calibrar FIT en tu impresora antes de imprimir el actuador.

Los asientos del V3A se modelan a nominal + FIT (0.1 en el diametro, ver
actuator_v3a_salida.FIT) y los cubos a nominal - FIT. Cada impresora deja los
agujeros chicos y los ejes grandes en distinta medida: estas probetas imprimen
cada ajuste con 4 holguras para elegir el FIT que calza en la tuya.

Genera, en piezas/:
    ProbetaAsientos42_V3A.STEP   4 asientos del 6806 (D42): 42.0, 42.1, 42.2, 42.3
    ProbetaAjustes_V3A.STEP      cubos D30 (6806) y D8 (MR148), agujeros D26 (6000),
                                 D14 (MR148), D9 (684) y agujeros piloto de pasador D4

Cada agujero o cubo lleva grabado su diametro. Como usarlas:
    - rodamiento en un asiento: el que entra a presion con el pulgar y no se cae
      boca abajo es el bueno. FIT = ese diametro - nominal.
    - cubos: el aro interior tiene que entrar deslizando sin juego.
    - pilotos D3.6 a D3.9: taladrar con broca 4.0 y meter un pasador 4 m6; el
      que queda firme sin rajar es el PILOT_D de actuator_v3a30e.py.
      D4.1 es la ranura de los pines del anillo: el pasador debe girar libre.
Imprimir con los mismos ajustes (material, capa, perimetros, velocidad) que el
actuador; plano sobre la cama, sin soportes.

Uso:
    python probeta_ajustes_v3a.py
Requiere CadQuery. Unidades: mm.
"""
from pathlib import Path

import cadquery as cq

import exportar_piezas_v3a as e

STEPS = (0.0, 0.1, 0.2, 0.3)       # holgura sumada (agujeros) o restada (cubos) al diametro
SEAT_H = 5.0                       # asiento sobre el piso; el 6806 mide 7 de ancho
SEAT_WALL = 3.0
SHOULDER = 3.0                     # el aro exterior apoya en el piso; el agujero deja empujarlo afuera
FLOOR_T = 2.0
PLATE_T = 5.0                      # alto de los asientos de la placa de ajustes (piso FLOOR_T)
PEG_H = 5.0
TEXT_H = 4.0
TEXT_DEPTH = 0.6


def cyl(d, z0, z1, xx=0.0, yy=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(xx, yy).circle(d / 2).extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def label(txt, xx, yy, z_top):
    return (cq.Workplane("XY").workplane(offset=z_top - TEXT_DEPTH).center(xx, yy)
            .text(txt, TEXT_H, TEXT_DEPTH + 0.01, combine=False, halign="center", valign="center"))


def fmt(d):
    return f"{d:.1f}"


def seats_42():
    """2 x 2 asientos del 6806 sobre un piso con agujero de expulsion."""
    nominal, pitch = 42.0, 52.0
    centers = [(pitch * (i % 2), pitch * (i // 2)) for i in range(4)]
    half = (nominal + 2 * SEAT_WALL) / 2
    body = box(-half, pitch + half, -half - 8, pitch + half + 8, 0, FLOOR_T)
    for (cx, cy), s in zip(centers, STEPS):
        bore = nominal + s
        body = (body.union(cyl(bore + 2 * SEAT_WALL, 0, FLOOR_T + SEAT_H, cx, cy))
                .cut(cyl(bore, FLOOR_T, FLOOR_T + SEAT_H + 0.01, cx, cy))
                .cut(cyl(nominal - 2 * SHOULDER, -0.01, FLOOR_T + 0.01, cx, cy)))
    # rotulos en el piso, entre cada asiento y el borde mas cercano
    for (cx, cy), s in zip(centers, STEPS):
        side = -1 if cy == 0 else 1
        body = body.cut(label(fmt(nominal + s), cx, cy + side * (half + 4), FLOOR_T))
    return body.val()


def fits_plate():
    """Placa por filas; cada fila son grupos (nominal, paso, 'agujero' o 'cubo', holguras)."""
    rows = [
        [(30.0, 38.0, "cubo", STEPS)],
        [(26.0, 38.0, "agujero", STEPS)],
        [(14.0, 22.0, "agujero", STEPS), (8.0, 16.0, "cubo", STEPS)],
        [(9.0, 18.0, "agujero", STEPS),
         (4.0, 13.0, "agujero", (-0.4, -0.3, -0.2, -0.1, 0.0, 0.1))],   # pilotos y ranura de pasador
    ]
    gap = SEAT_WALL + 8.0                       # borde del buje -> fila siguiente: rotulo de 4 + luz
    width = max(sum(p * len(st) for _n, p, _k, st in row) for row in rows) + 6
    y = 0.0
    feats = []
    for row in rows:
        tall = max(n for n, _p, _k, _st in row)
        y += tall / 2 + SEAT_WALL + 1
        xx = (width - sum(p * len(st) for _n, p, _k, st in row)) / 2
        for nominal, pitch, kind, steps in row:
            for s in steps:
                d = nominal + s if kind == "agujero" else nominal - s
                feats.append((kind, d, xx + pitch / 2, y, nominal))
                xx += pitch
        y += tall / 2 + gap
    # piso fino con un buje alrededor de cada agujero: menos plastico que una placa maciza
    body = box(0, width, -3, y - 2, 0, FLOOR_T)
    for kind, d, xx, yy, nominal in feats:
        if kind == "agujero":
            body = (body.union(cyl(d + 2 * SEAT_WALL, 0, PLATE_T, xx, yy))
                    .cut(cyl(d, -0.01, PLATE_T + 0.01, xx, yy)))
        else:
            body = body.union(cyl(d, FLOOR_T, FLOOR_T + PEG_H, xx, yy))
        body = body.cut(label(fmt(d), xx, yy + nominal / 2 + SEAT_WALL + 3.5, FLOOR_T))
    return body.val()


def main():
    out = Path(__file__).resolve().parent / "piezas"
    for name, shape in (("ProbetaAsientos42_V3A", seats_42()), ("ProbetaAjustes_V3A", fits_plate())):
        bb = shape.BoundingBox()
        solids = len(cq.Workplane().add(shape).solids().vals())
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {solids} cuerpo(s),"
              f" valido {shape.isValid()}")
        e.write_step(out / f"{name}.STEP", {name: shape})
        print("escrito:", out / f"{name}.STEP")


if __name__ == "__main__":
    main()
