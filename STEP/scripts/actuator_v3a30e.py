"""ActuatorV3A30E - reductor 30:1 con encoder de salida y pines de salida de acero.

Parte del 30:1 (actuator_v3a30.py) y cambia:
    OutputCarrier30E_V3A   plato D51 sin pines impresos: 6 pines de acero a presion
    AnilloPines30E_V3A     anillo bajo el disco inferior: el otro apoyo de los 6 pines
    Stator30E_V3A          carcasa 30:1 con la ranura del anillo en la base
    OutputFlange30E_V3A    brida de salida con 60 dientes m1 en la parte superior
    BearingHousing30E_V3A  alojamiento con brazo, buje de 2 x 684ZZ y lengueta del sensor
    EngranajeSensor_V3A    engranaje 60 dientes m1 (1:1 con la brida) que lleva el iman
    PortaIman_V3A          porta-iman en la punta inferior del eje del sensor
    SoporteSensor_V3A      bandeja de la placa del sensor, altura regulable (ranuras)
    Pin_4x24_ISO8734       ahora tambien los 6 pines de salida (31 + 6 por actuador)

El encoder no puede ir sobre el eje de salida: todo lo que esta sobre el eje gira
(porta-pines, brida y eslabon arriba, leva abajo). Se mide con un engranaje 1:1 a un
costado: el angulo del sensor es el de la salida, absoluto en toda la vuelta.

Dos versiones, con las mismas piezas:
    ActuadorHombro30E_V3A  sobre el soporte de banco (placa de 6 mm en las orejas)
    ActuadorCodo30E_V3A    sobre el bicep (placa de 8 mm en las orejas)
Cambian la posicion del sensor (giro del alojamiento en multiplos de 90 grados) y
los tornillos de las orejas.

Genera (reemplazado por el 30M, queda como referencia):
    STEP/piezas/<Pieza>.STEP                  piezas nuevas
    STEP/legado/30E/
        ActuadorHombro30E_V3A.STEP, ActuadorCodo30E_V3A.STEP
        BOM_ActuatorV3A30E.csv                por actuador (iguales en las dos versiones)
        ensamblaje_sw/colocaciones_v3a30e.csv para ArmarActuador_V3A30E.bas
        piezas/                               copia de las piezas que usa

Uso:
    python actuator_v3a30e.py            (lee ../fuente/ActuatorV3.STEP; otro STEP como argumento)

Agujeros de pasadores impresos a PILOT_D (3.8) y taladrados a REAM_D (4.0) al armar:
las verificaciones usan las piezas taladradas.

Verifica: interferencias del actuador en la pose de referencia y con la leva en
otras tres posiciones, engrane brida-sensor en un paso completo de diente, y cada
version contra su entorno en el brazo (soporte o bicep fijos, eslabon de salida
girando una vuelta). Requiere CadQuery y numpy. Unidades: mm.
"""
import csv
import math
import sys

import cadquery as cq

import actuator_v3a_salida as a
import actuator_v3a30 as v
import exportar_piezas_v3a as e
import exportar_brazo_v3a as b
import accesorios_v3a as x
import pinza_v3a as p
import rutas as R
from exportar_ensamblaje_sw import array_data

# --- Pines de salida: acero, apoyados en los dos extremos -------------------
OUT_PIN_D = 4.0                # ISO 8734 4 m6 x 24, el mismo pasador del anillo
OUT_PIN_L = 24.0
PILOT_D = 3.8                  # agujero impreso de los pines: se taladra a REAM_D despues de imprimir
REAM_D = 4.0                   # broca 4.0: el pin m6 (+0.004 a +0.012) entra a presion
PLATE_D = 51.0                 # libra los pines del anillo (r 26) por 0.5
PLATE_T = 2.5                  # z 21 a 23.5; queda 0.5 bajo el alojamiento (z 24)
OUT_PIN_Z0 = a.Z_PLATE_BOT + PLATE_T - OUT_PIN_L   # -0.5: la punta superior al ras del plato

# --- Anillo inferior y ranura en la base de la carcasa ------------------------
RING_R = (13.5, 22.5)          # 2.5 mm de pared a cada lado del agujero D4
RING_Z = (-1.1, 1.6)           # 0.4 mm de luz al fondo de la ranura y al disco inferior (z 2)
GROOVE_R = (13.0, 23.0)
GROOVE_Z0 = -1.5               # la base mide 3 mm; queda 1.5 sobre el adaptador del motor

# --- Engranaje de salida y del sensor (1:1) ------------------------------------
GEAR_M = 1.0
GEAR_Z = 60                    # diametro primitivo 60 = brida D62 en la punta del diente
GEAR_PA = math.radians(20.0)
GEAR_THIN = 0.125              # se le quita al espesor de cada diente: juego total 0.25 mm (FDM)
CENTER_D = GEAR_M * GEAR_Z     # distancia entre ejes
FLANGE_TEETH_Z0 = 46.6         # sobre las tuercas cautivas del eslabon (z 43 a 46.4)
SENSOR_GEAR_Z = (47.1, 50.5)   # 0.5 bajo el eslabon (z 51) y sobre la brida lisa
SENSOR_HUB_D = 10.0
NECK_D = 5.2                   # apoyo del aro interior del 684ZZ (d_b max, NSK)
NECK_H = 0.5

# --- Buje del sensor en el alojamiento ----------------------------------------
SENSOR_DEG = 45.0              # brazo entre dos orejas (0 y 90): libra las cabezas M4
ARM_Z = (37.0, 42.0)           # sobre la placa del bicep (z 36) y bajo la brida (z 43)
ARM_W = 12.0
ARM_X0 = 20.0                  # arranca dentro del cuerpo D54
BRG_d, BRG_D, BRG_B = 4.0, 9.0, 4.0    # 684ZZ
BOSS_D = 14.0
BOSS_TOP = FLANGE_TEETH_Z0     # 0.5 bajo el engranaje del sensor
BOSS_RIB_BORE = 7.0            # apoya los aros exteriores, libra los interiores
TAB_X = (67.0, 70.0)
TAB_W = 20.0
TAB_Z0 = 28.0                  # sobre la bandeja en su punto mas alto (27.4)
TAB_SCREW_Y = 7.0              # la tuerca queda fuera del porta-iman (r 5.5)
TAB_SCREW_Z = 33.0

# --- Eje, iman y porta-iman ------------------------------------------------------
SHAFT_L = 16.0                 # ISO 2338 4 m6 x 16 A1 (inoxidable, no magnetico)
SHAFT_TOP = 50.3
MAGNET_D, MAGNET_H = 6.0, 2.5  # iman diametral D6 x 2.5 (el que traen los AS5600/MT6701)
HOLDER_D = 11.0
HOLDER_Z0 = 30.4               # cara inferior del iman
AIR_GAP = 1.0                  # iman -> cara del chip; regulable con las ranuras

# --- Bandeja del sensor --------------------------------------------------------
TRAY_X = (46.5, 73.0)
TRAY_W = 26.0                  # placa de hasta 25 x 25
TRAY_T = 2.5
TRAY_TOP = 25.4                # nominal: placa 1.6 + chip 1.75 + AIR_GAP bajo el iman
LEG_T = 3.0
SLOT_TRAVEL = 2.0              # +-2 mm de ajuste de altura
TIE_SLOT = (2.0, 4.0)          # ranuras para precinto de 2.5 mm

# --- Versiones -----------------------------------------------------------------
# giro del alojamiento (multiplo de 90: el patron de orejas se repite) y espesor de
# la placa apretada bajo las cabezas de las orejas
VERSIONS = {
    "ActuadorHombro30E_V3A": {"turn": 0.0, "plate_t": a.BENCH_PLATE_T, "joint": "Hombro"},
    "ActuadorCodo30E_V3A": {"turn": 0.0, "plate_t": a.BICEP_T, "joint": "Codo"},
}
EAR_BOLT_L = 50.0


def at(xx, yy, zz, deg=0.0):
    return e.at(xx, yy, zz, deg)


def rz(deg):
    return at(0, 0, 0, deg)


def gear_outline(m, z, pa, thin):
    """Evolvente con un diente centrado en +X; `thin` se resta al espesor en el primitivo."""
    rp = m * z / 2
    rb, ra, rf = rp * math.cos(pa), rp + m, rp - 1.25 * m
    inv = lambda t: math.tan(t) - t
    half = lambda r: math.pi / (2 * z) - thin / (2 * rp) + inv(pa) - inv(math.acos(min(1.0, rb / r)))
    r0 = max(rb, rf)
    flank = ([(rf, half(rb))] if rf < rb else []) + [(r0 + (ra - r0) * i / 10, half(r0 + (ra - r0) * i / 10))
                                                      for i in range(11)]
    pts = []
    for k in range(z):
        c = 2 * math.pi * k / z
        pts += [(r * math.cos(c - h), r * math.sin(c - h)) for r, h in flank]
        pts += [(r * math.cos(c + h), r * math.sin(c + h)) for r, h in reversed(flank)]
    return pts


def gear_prism(z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0)
            .polyline(gear_outline(GEAR_M, GEAR_Z, GEAR_PA, GEAR_THIN)).close().extrude(z1 - z0))


def cyl(d, z0, z1, xx=0.0, yy=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(xx, yy).circle(d / 2).extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return p.box(x0, x1, y0, y1, z0, z1)


# --- Piezas (sistema del actuador, sin el giro POSE_DEG) ----------------------------
def make_carrier(hole=PILOT_D):
    """Porta-pines: plato D51 con 6 agujeros para pines de acero, cubo igual al V3A."""
    z0, z1 = a.Z_PLATE_BOT, a.Z_PLATE_BOT + PLATE_T
    body = (cyl(PLATE_D, z0, z1)
            .union(cyl(a.SHOULDER_D, z1, a.Z_BRG_A))
            .union(cyl(a.BRG_d - a.FIT, a.Z_BRG_A, a.Z_HUB_TOP)))
    pin_holes = (cq.Workplane("XY").workplane(offset=z0).pushPoints(a.polar(a.PIN_R, a.PIN_N, 30.0))
                 .circle(hole / 2).extrude(PLATE_T))
    light = (cq.Workplane("XY").workplane(offset=z0).pushPoints(a.polar(a.PIN_R, a.PIN_N, 0.0))
             .circle(a.PLATE_HOLE_D / 2).extrude(PLATE_T))
    bolts = a.polar(a.HUB_BOLT_R, a.HUB_BOLT_N, 45.0)
    bolt_holes = (cq.Workplane("XY").workplane(offset=z0).pushPoints(bolts)
                  .circle(a.M4_CLEAR / 2).extrude(a.Z_HUB_TOP - z0))
    relief = cyl(a.SHAFT_RELIEF_D, z0, z0 + a.SHAFT_RELIEF_DEPTH)
    return (body.cut(pin_holes).cut(light).cut(bolt_holes).cut(relief)
            .cut(a.hex_pocket(bolts, z0, a.NUT_POCKET_DEPTH))).val()


def make_ring(hole=PILOT_D):
    ring = cq.Workplane("XY").workplane(offset=RING_Z[0]).circle(RING_R[1]).circle(RING_R[0]).extrude(
        RING_Z[1] - RING_Z[0])
    holes = (cq.Workplane("XY").workplane(offset=RING_Z[0]).pushPoints(a.polar(a.PIN_R, a.PIN_N, 30.0))
             .circle(hole / 2).extrude(RING_Z[1] - RING_Z[0]))
    return ring.cut(holes).val()


def make_stator(stator30):
    groove = (cq.Workplane("XY").workplane(offset=GROOVE_Z0).circle(GROOVE_R[1]).circle(GROOVE_R[0])
              .extrude(-GROOVE_Z0))
    out = cq.Workplane("XY").add(stator30).cut(groove).val().clean()
    if len(out.Solids()) != 1:
        raise ValueError(f"la carcasa quedo en {len(out.Solids())} cuerpos")
    return out


def make_flange():
    """Brida V3A con 60 dientes m1 desde z 46.6 hasta la cara del eslabon."""
    f = a.make_flange()
    cut = cyl(a.FLANGE_D + 2, FLANGE_TEETH_Z0, a.Z_FLANGE_TOP).cut(gear_prism(FLANGE_TEETH_Z0, a.Z_FLANGE_TOP))
    return f.cut(cut).val().clean()


def make_housing():
    """Alojamiento V3A con brazo a SENSOR_DEG: buje de dos 684ZZ y lengueta del sensor."""
    cx = CENTER_D
    arm = (box(ARM_X0, TAB_X[1], -ARM_W / 2, ARM_W / 2, *ARM_Z)
           .union(cyl(BOSS_D, ARM_Z[0], BOSS_TOP, cx))
           .union(box(TAB_X[0], TAB_X[1], -TAB_W / 2, TAB_W / 2, TAB_Z0, ARM_Z[1])))
    seat = BRG_D + a.FIT
    cuts = (cyl(seat, ARM_Z[0], ARM_Z[0] + BRG_B, cx)
            .union(cyl(BOSS_RIB_BORE, ARM_Z[0], BOSS_TOP, cx))
            .union(cyl(seat, BOSS_TOP - BRG_B, BOSS_TOP, cx))
            .union(cq.Workplane("YZ").workplane(offset=TAB_X[0])
                   .pushPoints([(sy * TAB_SCREW_Y, TAB_SCREW_Z) for sy in (1, -1)])
                   .circle(a.M3_CLEAR / 2).extrude(TAB_X[1] - TAB_X[0])))
    arm = arm.cut(cuts).rotate((0, 0, 0), (0, 0, 1), SENSOR_DEG)
    # el brazo no entra en los asientos de los 6806 ni en el nervio
    body = cq.Workplane("XY").add(a.make_housing().val()).union(
        arm.cut(cyl(a.BRG_D + a.FIT, a.Z_STATOR_TOP, a.Z_HOUSING_TOP)))
    out = body.val().clean()
    if len(out.Solids()) != 1:
        raise ValueError(f"el alojamiento quedo en {len(out.Solids())} cuerpos")
    return out


def sensor_axis():
    t = math.radians(SENSOR_DEG)
    return CENTER_D * math.cos(t), CENTER_D * math.sin(t)


def make_sensor_gear(hole=PILOT_D):
    """Engranaje del sensor en su sistema local (eje en el origen, diente en +X)."""
    z0, z1 = SENSOR_GEAR_Z
    g = (gear_prism(z0, z1).union(cyl(SENSOR_HUB_D, z0, z1))
         .union(cyl(NECK_D, BOSS_TOP, z0)))
    return g.cut(cyl(hole, BOSS_TOP, z1)).val()


def make_holder(hole=PILOT_D):
    z_top = ARM_Z[0]
    body = cyl(HOLDER_D, HOLDER_Z0, z_top - NECK_H).union(cyl(NECK_D, z_top - NECK_H, z_top))
    shaft_bottom = SHAFT_TOP - SHAFT_L
    cuts = (cyl(hole, shaft_bottom, z_top)
            .union(cyl(MAGNET_D + a.FIT, HOLDER_Z0, HOLDER_Z0 + MAGNET_H)))
    return body.cut(cuts).val()


def make_tray():
    """Bandeja en el sistema del brazo del sensor (eje del sensor en x = CENTER_D, y = 0)."""
    leg_x0 = TAB_X[1]
    z_tray0 = TRAY_TOP - TRAY_T
    leg_top = TAB_SCREW_Z + 4.0 + SLOT_TRAVEL
    body = (box(TRAY_X[0], TRAY_X[1], -TRAY_W / 2, TRAY_W / 2, z_tray0, TRAY_TOP)
            .union(box(leg_x0, leg_x0 + LEG_T, -TAB_W / 2, TAB_W / 2, z_tray0, leg_top)))
    slots = cq.Workplane("XY")
    for sy in (1, -1):
        slots = slots.union(
            cq.Workplane("YZ").workplane(offset=leg_x0).center(sy * TAB_SCREW_Y, TAB_SCREW_Z)
            .slot2D(2 * SLOT_TRAVEL + a.M3_CLEAR, a.M3_CLEAR, 90).extrude(LEG_T))
    # cruz de centrado sobre el eje del iman y ranuras para precintos
    cx = CENTER_D
    mark = (box(cx - 6, cx + 6, -0.3, 0.3, TRAY_TOP - 0.4, TRAY_TOP)
            .union(box(cx - 0.3, cx + 0.3, -6, 6, TRAY_TOP - 0.4, TRAY_TOP)))
    ties = cq.Workplane("XY")
    for sy in (1, -1):
        for xx in (TRAY_X[0] + 3.0, leg_x0 - 3.0 - TIE_SLOT[0]):
            ties = ties.union(box(xx, xx + TIE_SLOT[0], sy * 9.0 - TIE_SLOT[1] / 2, sy * 9.0 + TIE_SLOT[1] / 2,
                                  z_tray0, TRAY_TOP))
    return body.cut(slots).cut(mark).cut(ties).val()


def ring_shape(d_out, d_in, h):
    return cq.Workplane("XY").circle(d_out / 2).circle(d_in / 2).extrude(h).val()


# --- Ensamblaje ---------------------------------------------------------------------
def gear_phase(theta_deg, pose_deg):
    """Giro del engranaje del sensor que engrana con la brida (dientes en pose + 6k)."""
    pitch = 360.0 / GEAR_Z
    return (2 * theta_deg + 180.0 + pitch / 2 - pose_deg) % pitch


def sensor_instances(turn, out_deg=0.0):
    """Eje, rodamientos, engranaje, porta-iman, iman, bandeja y tornillos del sensor."""
    theta = SENSOR_DEG + turn
    sx, sy = CENTER_D * math.cos(math.radians(theta)), CENTER_D * math.sin(math.radians(theta))
    spin = gear_phase(theta, a.POSE_DEG) - out_deg          # la brida gira out_deg, el sensor al reves
    axis = lambda zz, deg=0.0: at(sx, sy, zz, deg)
    arm = rz(theta)                                          # sistema del brazo: x radial
    t = TAB_X[1] + LEG_T
    head_y = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90.0)     # vastago hacia -x
    out = [
        ("EngranajeSensor_V3A-1", "EngranajeSensor_V3A", axis(0, spin)),
        ("PortaIman_V3A-1", "PortaIman_V3A", axis(0, spin)),
        ("Pin_4x16_ISO2338-1", "Pin_4x16_ISO2338", axis(SHAFT_TOP - SHAFT_L, spin)),
        ("Iman_D6x2_5-1", "Iman_D6x2_5", axis(HOLDER_Z0, spin)),
        ("Bearing684ZZ-1", "Bearing684ZZ", axis(ARM_Z[0])),
        ("Bearing684ZZ-2", "Bearing684ZZ", axis(BOSS_TOP - BRG_B)),
        ("SoporteSensor_V3A-1", "SoporteSensor_V3A", arm),
    ]
    for i, sgn in enumerate((1, -1), 1):
        out.append((f"Screw_M3x10_ISO4762-{i}", "Screw_M3x10_ISO4762",
                    arm * at(t, sgn * TAB_SCREW_Y, TAB_SCREW_Z) * head_y))
        out.append((f"Nut_M3_ISO4032-{i}", "Nut_M3_ISO4032",
                    arm * at(TAB_X[0] - p.NUT["M3"][2], sgn * TAB_SCREW_Y, TAB_SCREW_Z) * head_y))
    return out


ROTATING = ("OutputCarrier30E_V3A", "AnilloPines30E_V3A", "OutputFlange30E_V3A",
            "BearingSpacer_V3A", "Screw_M4x25_ISO4762")


def build(original_step):
    phase = v.find_pin_phase()
    parts, inst, profile = v.build(original_step, phase)
    pose = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a.POSE_DEG)

    new = {
        "Stator30E_V3A": (make_stator(parts["Stator30_V3A"][0]), "Impresa",
                          "Carcasa 30:1 con ranura para el anillo de pines", ""),
        "OutputCarrier30E_V3A": (make_carrier(), "Impresa", "Porta-pines D51 para 6 pines de acero (agujeros D3.8: taladrar a 4.0)", ""),
        "AnilloPines30E_V3A": (make_ring(), "Impresa", "Anillo inferior de los pines de salida (agujeros D3.8: taladrar a 4.0)", ""),
        "OutputFlange30E_V3A": (make_flange(), "Impresa", "Brida de salida D62 con 60 dientes m1", ""),
        "BearingHousing30E_V3A": (make_housing(), "Impresa",
                                  "Alojamiento de rodamientos con buje del encoder", ""),
        "EngranajeSensor_V3A": (make_sensor_gear(), "Impresa", "Engranaje del encoder, 60 dientes m1 (agujero D3.8: taladrar a 4.0)", ""),
        "PortaIman_V3A": (make_holder(), "Impresa", "Porta-iman del encoder (agujero D3.8: taladrar a 4.0)", ""),
        "SoporteSensor_V3A": (make_tray(), "Impresa", "Bandeja regulable de la placa del sensor", ""),
        "Bearing684ZZ": (ring_shape(BRG_D, BRG_d, BRG_B), "Comprada",
                         "Rodamiento 684ZZ 4x9x4 (envolvente)", "ISO 15"),
        "Pin_4x16_ISO2338": (cq.Workplane("XY").circle(2.0).extrude(SHAFT_L).val(), "Comprada",
                             "Pasador cilindrico 4 m6 x 16, inoxidable A1 (eje del encoder)", "ISO 2338"),
        "Iman_D6x2_5": (cq.Workplane("XY").circle(MAGNET_D / 2).extrude(MAGNET_H).val(), "Comprada",
                        "Iman de neodimio D6 x 2.5 magnetizado diametralmente", ""),
        "Screw_M4x50_ISO4762": (e.socket_head_screw(EAR_BOLT_L), "Comprada",
                                "Tornillo Allen cabeza cilindrica M4x50", "ISO 4762"),
        "Screw_M3x10_ISO4762": (p.cap_screw("M3", 10), "Comprada",
                                "Tornillo Allen cabeza cilindrica M3x10", "ISO 4762"),
        "Nut_M3_ISO4032": (p.hex_nut("M3"), "Comprada", "Tuerca hexagonal M3", "ISO 4032"),
    }
    replaced = {"Stator30_V3A": "Stator30E_V3A", "OutputCarrier_V3A": "OutputCarrier30E_V3A",
                "OutputFlange_V3A": "OutputFlange30E_V3A", "BearingHousing_V3A": "BearingHousing30E_V3A",
                "Screw_M4x40_ISO4762": "Screw_M4x50_ISO4762"}
    kept = {k: val for k, val in parts.items() if k not in replaced}
    parts = {**new, **kept}
    parts["Pin_4x24_ISO8734"] = (kept["Pin_4x24_ISO8734"][0], "Comprada",
                                 "Pasador cilindrico templado 4 m6 x 24 (anillo y salida)", "ISO 8734")

    base = []
    for name, part, loc in inst:
        if part in replaced:
            part = replaced[part]
            name = name.replace("Stator30_V3A", part).replace("OutputCarrier_V3A", part).replace(
                "OutputFlange_V3A", part).replace("BearingHousing_V3A", part).replace("M4x40", "M4x50")
        base.append((name, part, loc))
    base.append(("AnilloPines30E_V3A-1", "AnilloPines30E_V3A", pose))
    for i, (px, py) in enumerate(a.polar(a.PIN_R, a.PIN_N, 30.0 + a.POSE_DEG), 1):
        base.append((f"Pin_4x24_ISO8734-{31 + i}", "Pin_4x24_ISO8734", at(px, py, OUT_PIN_Z0)))
    return parts, base, profile, phase


def version(base, cfg):
    """Instancias de una version: alojamiento girado, sensor y tornillos de oreja largos."""
    turn = cfg["turn"]
    out = []
    for name, part, loc in base:
        if part == "BearingHousing30E_V3A":
            loc = rz(turn) * loc
        elif part == "Screw_M4x50_ISO4762":
            loc = at(0, 0, cfg["plate_t"]) * loc
        out.append((name, part, loc))
    return out + sensor_instances(turn)


# --- Verificaciones ---------------------------------------------------------------
def check_mesh_gears(parts, inst, turn):
    """Brida y engranaje del sensor: sin choque en un paso de diente, con juego."""
    flange = parts["OutputFlange30E_V3A"][0]
    gear = parts["EngranajeSensor_V3A"][0]
    pose = dict((n, l) for n, _p, l in inst)["OutputFlange30E_V3A-1"]
    worst = 0.0
    for k in range(13):
        deg = k * 0.5
        g = dict((n, l) for n, _p, l in sensor_instances(turn, deg))["EngranajeSensor_V3A-1"]
        vol = flange.moved(rz(deg) * pose).intersect(gear.moved(g)).Volume()
        worst = max(worst, vol)
    # juego: girando solo el sensor, cuanto puede avanzar hasta tocar
    play = None
    for step in range(1, 41):
        g = dict((n, l) for n, _p, l in sensor_instances(turn, 0.0))["EngranajeSensor_V3A-1"]
        g = g * rz(step * 0.01)
        if flange.moved(pose).intersect(gear.moved(g)).Volume() > 1e-4:
            play = (step - 1) * 0.01
            break
    print(f"  engrane brida-sensor: interferencia maxima {worst:.4f} mm3 en un paso de diente;"
          f" el sensor avanza {play if play is not None else '>0.4'} grados libres hacia un lado")
    if worst > 1e-3:
        raise ValueError("los engranajes chocan")


def at_cam_angle(inst, theta, turn=None):
    """Leva a theta; discos, salida y (con `turn`) engranaje del sensor donde corresponde."""
    out = []
    spin = rz(theta - v.CAM_LOWER_DEG)
    _, r1 = v.disc_state(theta, False)          # giro de la salida
    sensor = {n: l for n, _p, l in sensor_instances(turn, r1)} if turn is not None else {}
    for name, part, loc in inst:
        if part == "ShaftCam30_V3A":
            loc = spin * loc
        elif part in ("CycloidalGear30_V3A", "Bearing26x10x8"):
            upper = name.endswith("-2")
            c0, r0 = v.disc_state(v.CAM_LOWER_DEG, upper)
            c1, rr = v.disc_state(theta, upper)
            loc = at(c1[0], c1[1], 0) * rz(rr - r0) * at(-c0[0], -c0[1], 0) * loc
        elif part in ROTATING or (part == "Pin_4x24_ISO8734" and int(name.rsplit("-", 1)[1]) > 31) or (
                part == "Nut_M4_ISO4032" and int(name.rsplit("-", 1)[1]) not in b.EAR_NUTS):
            loc = rz(r1) * loc
        elif name in sensor:
            loc = sensor[name]
        out.append((name, part, loc))
    return out


def motor_aligned():
    """NEMA 17 con el plano del eje girado hacia el de la leva 30:1 (el rotor puede girar)."""
    m = x.make_motor()
    shaft = cyl(a.SHAFT_D + 0.02, x.Z_MOTOR + x.MOTOR_PILOT_H, x.Z_MOTOR + x.MOTOR_SHAFT_L + 0.01)
    turned = m.intersect(shaft).rotate((0, 0, 0), (0, 0, 1), v.CAM_LOWER_DEG - a.CAM_FLAT_DEG)
    return m.cut(shaft).union(turned).val()


def surroundings(joint):
    """Piezas vecinas en el sistema del actuador: (nombre, forma, fija o gira con la salida)."""
    pose = a.build()["OutputFlange_V3A"][1]
    dz = a.Z_FLANGE_TOP - (a.Z_STATOR_TOP + a.HOUSING_BASE_T)
    motor = [("Motor", motor_aligned(), cq.Location(), False),
             ("TapaMotor", x.make_motor_cover().val(), rz(b.COVER_DEG[joint]), False)]
    if joint == "Hombro":
        return motor + [("SoporteBanco", a.make_bench_bracket().val(), cq.Location(), False),
                        ("Bicep", a.make_bicep().val(), pose, True),
                        ("CanalBicep", x.make_bicep_duct().val(), pose * x.bicep_rib_frame()[0], True)]
    to_bicep = at(-a.BICEP_L, 0, -dz)
    return motor + [("Bicep", a.make_bicep().val(), to_bicep, False),
                    ("CanalBicep", x.make_bicep_duct().val(), to_bicep * x.bicep_rib_frame()[0], False),
                    ("Antebrazo", a.make_forearm().val(), pose, True),
                    ("CanalAntebrazo", x.make_forearm_duct().val(), pose * x.forearm_rib_frame()[0], True)]


def check_surroundings(parts, inst, joint):
    """Actuador contra su entorno; el eslabon de salida da una vuelta completa de a 15 grados."""
    shapes = {n: parts[pt][0].moved(l) for n, pt, l in inst}
    with_output = {n for n, pt, _l in inst if pt in ROTATING}     # atornillado al eslabon
    ok = True
    for sname, shape, loc, turns in surroundings(joint):
        for deg in (range(0, 360, 15) if turns else (0,)):
            other = shape.moved(rz(deg) * loc)
            ob = other.BoundingBox()
            for n, s in shapes.items():
                if n.startswith(("Screw_M4x50", "Nut_M4")):
                    continue        # tornillos de las orejas: pasan por la placa vecina
                if turns and n in with_output:
                    continue
                sb = s.BoundingBox()
                if (sb.xmax < ob.xmin or ob.xmax < sb.xmin or sb.ymax < ob.ymin or ob.ymax < sb.ymin
                        or sb.zmax < ob.zmin or ob.zmax < sb.zmin):
                    continue
                vol = s.intersect(other).Volume()
                if vol > 0.05:
                    ok = False
                    print(f"  INTERFERENCIA {sname} a {deg} grados / {n}: {vol:.3f} mm3")
    print(f"  {joint}: " + ("sin interferencias con su entorno" if ok else "REVISAR entorno"))
    return ok


def report_loads():
    """Pines de salida apoyados en el anillo y en el plato; contacto con el disco."""
    k_span = (RING_Z[0] + RING_Z[1]) / 2, a.Z_PLATE_BOT + PLATE_T / 2
    span = k_span[1] - k_span[0]
    z_lo = v.DISC_Z[0] + v.DISC_T / 2
    aa = z_lo - k_span[0]
    e_star = 1.0 / ((1 - v.NU_PLA ** 2) / v.E_PLA + (1 - v.NU_STEEL ** 2) / v.E_STEEL)
    r_eq = 1.0 / (2.0 / OUT_PIN_D - 2.0 / v.OUT_HOLE_D)       # pin dentro del agujero (conforme)
    print(f"\n  pines de salida apoyados en z {k_span[0]:.2f} y {k_span[1]:.2f} (luz {span:.1f} mm)")
    for t in v.T_OUT:
        f = 4 * v.DISC_SHARE * t * 1000 / (a.PIN_N * a.PIN_R)
        m = f * aa * (span - aa) / span
        sigma = 32 * m / (math.pi * OUT_PIN_D ** 3)
        r_ring = f * (span - aa) / span
        p_ring = r_ring / (OUT_PIN_D * (RING_Z[1] - RING_Z[0]))
        p_plate = (f * aa / span) / (OUT_PIN_D * PLATE_T)
        half_w = math.sqrt(4 * f * r_eq / (math.pi * v.DISC_T * e_star))
        p_disc = 2 * f / (math.pi * half_w * v.DISC_T)
        print(f"  T salida {t:4.1f} N.m: fuerza {f:5.1f} N, flexion del pin {sigma:5.1f} MPa,"
              f" aplastamiento anillo {p_ring:4.1f} MPa / plato {p_plate:4.1f} MPa,"
              f" contacto pin-disco {p_disc:4.1f} MPa")


# --- Salida -------------------------------------------------------------------------
def main(original_step):
    out_dir = R.LEGADO / "30E"
    out_dir.mkdir(parents=True, exist_ok=True)
    parts, base, _profile, _phase = build(original_step)
    report_loads()
    print()

    # las verificaciones usan las piezas ya taladradas a REAM_D (como quedan armadas);
    # los STEP llevan el agujero piloto que se imprime
    drilled = {"OutputCarrier30E_V3A": make_carrier, "AnilloPines30E_V3A": make_ring,
               "EngranajeSensor_V3A": make_sensor_gear, "PortaIman_V3A": make_holder}
    checked = dict(parts)
    for name, make in drilled.items():
        checked[name] = (make(REAM_D),) + parts[name][1:]

    ok = True
    for asm, cfg in VERSIONS.items():
        inst = version(base, cfg)
        print(f"== {asm}")
        check_mesh_gears(checked, inst, cfg["turn"])
        ok &= v.check_assembly(checked, inst, "pose de referencia")
        for deg in (17.0, 120.0, 233.0):
            moved = at_cam_angle(inst, v.CAM_LOWER_DEG - v.N_LOBES * deg, cfg["turn"])
            ok &= v.check_assembly(checked, moved, f"salida a {deg:.0f} grados")
        reducer = [i for i in inst if i[1] in ("Stator30E_V3A", "Pin_4x24_ISO8734", "CycloidalGear30_V3A",
                                               "ShaftCam30_V3A", "Bearing26x10x8", "Bearing14x8x4",
                                               "OutputCarrier30E_V3A", "AnilloPines30E_V3A")]
        for th in (v.CAM_LOWER_DEG + 37.0, v.CAM_LOWER_DEG + 151.0, v.CAM_LOWER_DEG + 263.0):
            ok &= v.check_assembly(checked, at_cam_angle(reducer, th), f"reductor con la leva a {th:.0f} grados")
        ok &= check_surroundings(checked, inst, cfg["joint"])
        VERSIONS[asm]["inst"] = inst
    if not ok:
        raise SystemExit("hay interferencias: no se escriben archivos")

    parts_dir = R.PIEZAS
    for name in parts:
        if not (parts_dir / f"{name}.STEP").exists() or name in (
                "Stator30E_V3A", "OutputCarrier30E_V3A", "AnilloPines30E_V3A", "OutputFlange30E_V3A",
                "BearingHousing30E_V3A", "EngranajeSensor_V3A", "PortaIman_V3A", "SoporteSensor_V3A",
                "Bearing684ZZ", "Pin_4x16_ISO2338", "Iman_D6x2_5"):
            e.write_step(parts_dir / f"{name}.STEP", {name: parts[name][0]})

    rows = []
    for asm, cfg in VERSIONS.items():
        inst = cfg["inst"]
        used = {pt for _n, pt, _l in inst}
        e.write_step(out_dir / f"{asm}.STEP", {k: val[0] for k, val in parts.items() if k in used}, inst, asm)
        print("escrito:", out_dir / f"{asm}.STEP", f"({len(inst)} instancias)")
        rows += [(asm, n, pt, l) for n, pt, l in inst]

    inst = VERSIONS["ActuadorHombro30E_V3A"]["inst"]
    qty = {}
    for _n, pt, _l in inst:
        qty[pt] = qty.get(pt, 0) + 1
    with open(out_dir / "BOM_ActuatorV3A30E.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Pieza", "Descripcion", "Cantidad", "Tipo", "Norma", "Archivo"])
        i = 0
        for i, (name, (_s, tipo, desc, norma)) in enumerate(
                sorted(((k, val) for k, val in parts.items() if k in qty),
                       key=lambda kv: kv[1][1] != "Impresa"), 1):
            w.writerow([i, name, desc, qty[name], tipo, norma, f"piezas/{name}.STEP"])
        w.writerow([i + 1, "Sensor_MT6701_o_AS5600", "Placa del sensor magnetico (hasta 25 x 25 mm)", 1,
                    "Comprada (sin modelo)", "", ""])

    sw_dir = out_dir / "ensamblaje_sw"
    sw_dir.mkdir(exist_ok=True)
    with open(sw_dir / "colocaciones_v3a30e.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ensamblaje", "Instancia", "Componente", "Tipo"]
                   + [f"r{i}" for i in range(9)] + ["tx_mm", "ty_mm", "tz_mm"])
        for asm, n, pt, l in rows:
            w.writerow([asm, n, pt, "pieza"] + [f"{val:.12g}" for val in array_data(l)])
    print("escrito:", out_dir / "BOM_ActuatorV3A30E.csv")
    print("escrito:", sw_dir / "colocaciones_v3a30e.csv", f"({len(rows)} filas)")
    R.empaquetar(out_dir, {pt for _a, _n, pt, _l in rows})


if __name__ == "__main__":
    main(R.original_step())
