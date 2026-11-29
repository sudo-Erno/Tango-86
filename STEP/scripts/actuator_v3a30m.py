"""ActuatorV3A30M - reductor 30:1 con encoder en la cola del motor y sensor de cero.

Parte del 30E (actuator_v3a30e.py): mismo reductor con pines de salida de acero,
anillo inferior y carcasa con ranura. Saca el encoder lateral (brazo, engranajes,
684ZZ) y mide en el eje:

    Motor_NEMA17_40D        NEMA 17 de 40 mm de doble eje (envolvente nominal)
    PortaImanMotor_V3A      buje sobre el eje trasero con el iman D8 x 2.5 diametral
    TapaMotorEncoder_V3A    tapa de motor con el alojamiento de la placa MT6701 en el eje
    BearingHousing30M_V3A   alojamiento V3A con el bolsillo del sensor Hall de cero
    OutputFlange30M_V3A     brida V3A con el iman D3 x 2 del cero
    GalgaIman_V3A           herramienta: deja el iman a la altura justa al pegarlo
    CentradorChip_V3A       herramienta: centra el chip de la placa sobre el eje

El MT6701 lee el motor: angulo de salida = angulo del motor / 30 (0.0007 grados por
cuenta en la salida). Es absoluto solo dentro de 12 grados de salida (una vuelta
del motor); el Hall marca el cero de la salida para resolver esa vuelta.

Datos del MT6701 (hoja de datos MagnTek, Rev 0.1): iman recomendado D8 x 2.5
diametral, entrehierro maximo 2.0 mm, desalineacion maxima 0.3 mm, SOP-8 de
1.45 a 1.75 de alto, cuerpo 4.7-5.1 x 3.8-4.0.
Sensor Hall A3144 en encapsulado UA (Allegro): cuerpo 4.04-4.17 x 2.97-3.10 x
1.47-1.57, paso de patas 1.27.

Cuatro versiones, una carpeta autocontenida cada una (en STEP/):
    actuadores/Hombro/ConEncoder   ActuadorHombro30M_V3A  (soporte de banco, placa de 6 mm)
    actuadores/Hombro/SinEncoder   ActuadorHombro30_V3A
    actuadores/Codo/ConEncoder     ActuadorCodo30M_V3A    (bicep, placa de 8 mm)
    actuadores/Codo/SinEncoder     ActuadorCodo30_V3A
Hombro y codo cambian los tornillos de las orejas y hacia donde mira la abrazadera
de la tapa. Sin encoder: alojamiento, brida y tapa lisos y motor de un eje.
Cada carpeta lleva <Actuador>.STEP, piezas/, BOM.csv, LEEME.md, ArmarActuador.bas
(copia de ArmarActuador_Carpeta.bas) y ensamblaje_sw/colocaciones.csv.
Las piezas nuevas tambien se escriben en STEP/piezas/ (biblioteca comun de los scripts).

Uso:
    python actuator_v3a30m.py            (lee ../fuente/ActuatorV3.STEP; otro STEP como argumento)
Antes tienen que existir los STEP/piezas/*.STEP del V3A, del 30:1 y del 30E.
"""
import csv
import math
import sys

import cadquery as cq

import actuator_v3a_salida as a
import actuator_v3a30 as v
import actuator_v3a30e as E
import exportar_piezas_v3a as e
import exportar_brazo_v3a as b
import accesorios_v3a as x
import pinza_v3a as p
import rutas as R
from exportar_ensamblaje_sw import array_data

at, rz, cyl, box = E.at, E.rz, E.cyl, E.box
BACK = x.Z_MOTOR_BACK                  # -48: cara trasera del motor

# --- Motor de doble eje (nominal: confirmar con calibre) -------------------------
REAR_SHAFT_L = 13.0            # eje trasero D5; el buje admite de 7.5 a 17.5
REAR_BOSS_H = 2.0              # resalte trasero de hasta 2 mm y D22 (libre en todas las piezas)
REAR_BOSS_D = 22.0

# --- Iman del encoder sobre el eje trasero --------------------------------------
MAG_D, MAG_H = 8.0, 2.5        # recomendado por MagnTek para el MT6701
HOLDER_D = 12.0
HOLDER_GAP = REAR_BOSS_H + 0.5     # luz entre el buje y la cara del motor
HOLDER_BORE = 15.0             # D5.1: se desliza y se pega; acepta ejes de 7.5 a 17.5
HOLDER_BORE_D = 5.1
HOLDER_FLOOR = 1.0
Z_HOLDER_TOP = BACK - HOLDER_GAP
Z_MAG_FACE = Z_HOLDER_TOP - HOLDER_BORE - HOLDER_FLOOR - MAG_H     # -69

# --- Placa del sensor en la tapa ------------------------------------------------
AIR_GAP = 1.0                  # cara del iman -> cara del chip (maximo 2.0)
CHIP_A_MAX = 1.75              # SOP-8: alto maximo
BOARD_T = 1.6                  # placa mas fina: el entrehierro crece (0.8 mm -> 1.8)
BOARD_MAX = 24.0               # placa cuadrada de hasta 24 x 24
Z_CHIP = Z_MAG_FACE - AIR_GAP
Z_BOARD_TOP = Z_CHIP - CHIP_A_MAX
Z_BOARD_BOT = Z_BOARD_TOP - BOARD_T
CUP_R_IN = 17.3                # libra la diagonal de 24 x 24 (16.97)
CUP_R_OUT = 19.0               # dentro de las cabezas traseras del motor (r 19.2 si las hay)
STOP_R_IN = 13.0               # tope sobre la cara trasera: anillo r 13 a 19
LEDGE_R = 12.5                 # la placa apoya de r 12.5 hacia afuera (esquinas)
RELIEF_H = 2.5                 # lugar para componentes del dorso de la placa
DECK_T = 2.0
Z_COVER_BOT = Z_BOARD_BOT - RELIEF_H - DECK_T
COVER_TOP_GAP = 1.0            # el tope trasero fija la tapa; arriba queda luz al adaptador
CAP_VENT_R = (21.0, 28.0)

# --- Herramientas -------------------------------------------------------------
JIG_D = 2 * STOP_R_IN - 0.2    # entra en el tope de la tapa
JIG_FLANGE_D = 30.0
CHIP_WINDOW = (5.1 + 0.2, 4.0 + 0.2)     # cuerpo SOP-8 maximo + 0.1 por lado
JIG_BOSS = 9.0
JIG_BOSS_H = 3.0
JIG_BOSS_LIFT = 0.3            # la cara del centrador queda 0.3 sobre la placa
GAUGE_D = 36.0

# --- Sensor de cero: Hall A3144 (UA) en el alojamiento, iman en la brida ----------
HALL_W, HALL_H, HALL_T = 4.17, 3.10, 1.57          # maximos del encapsulado UA
HALL_PITCH, HALL_LEAD_W, HALL_LEAD_T = 1.27, 0.44, 0.38
HALL_R = 24.15                 # 1.45 de pared al asiento del 6806 y 1.2 al exterior
HALL_POCKET = (HALL_W + 0.3, HALL_H + 0.2, HALL_T + 0.13)   # tangencial, radial, hondo
LEAD_SLOT_W, LEAD_SLOT_D = 3.4, 1.2
LEAD_GROOVE_Z0 = 37.0          # las patas bajan por fuera del cuerpo hasta aca (bicep: z 36)
ZERO_MAG_D, ZERO_MAG_H = 3.0, 2.0                  # axial, sur hacia el Hall
ZERO_MAG_DEG = 30.0            # entre dos tuercas del eslabon (0 + 60k)

# cada version va a STEP/actuadores/<articulacion>/<variante>/
VERSIONS = {
    "ActuadorHombro30M_V3A": {"plate_t": a.BENCH_PLATE_T, "joint": "Hombro", "encoder": True},
    "ActuadorHombro30_V3A": {"plate_t": a.BENCH_PLATE_T, "joint": "Hombro", "encoder": False},
    "ActuadorCodo30M_V3A": {"plate_t": a.BICEP_T, "joint": "Codo", "encoder": True},
    "ActuadorCodo30_V3A": {"plate_t": a.BICEP_T, "joint": "Codo", "encoder": False},
}
FOLDER = {True: "ConEncoder", False: "SinEncoder"}

# sin encoder: alojamiento, brida y tapa lisas, motor de un eje
PLAIN = {"BearingHousing30M_V3A": "BearingHousing_V3A", "OutputFlange30M_V3A": "OutputFlange_V3A",
         "Motor_NEMA17_40D": "Motor_NEMA17_40S"}
ENCODER_ONLY = ("PortaImanMotor_V3A", "Iman_D8x2_5", "Iman_D3x2_axial", "Hall_A3144_UA")

ROTATING = ("OutputCarrier30E_V3A", "AnilloPines30E_V3A", "OutputFlange30M_V3A", "OutputFlange_V3A",
            "BearingSpacer_V3A", "Screw_M4x25_ISO4762", "Iman_D3x2_axial")
SPINNING = ("PortaImanMotor_V3A", "Iman_D8x2_5")   # giran con el rotor (simetricos)


# --- Piezas ---------------------------------------------------------------------
def make_motor(spin=0.0, rear=True):
    """NEMA 17 de 40 mm (con `rear`, eje trasero D5) en el sistema del actuador; `spin` gira el rotor."""
    m = cq.Workplane("XY").add(E.motor_aligned())
    if rear:
        m = m.union(cyl(a.SHAFT_D, BACK - REAR_SHAFT_L, BACK))
    if spin:
        shaft = cyl(a.SHAFT_D + 0.02, x.Z_MOTOR + x.MOTOR_PILOT_H, x.Z_MOTOR + x.MOTOR_SHAFT_L + 0.01)
        m = m.cut(shaft).union(m.intersect(shaft).rotate((0, 0, 0), (0, 0, 1), spin))
    return m.val()


def make_holder():
    body = cyl(HOLDER_D, Z_MAG_FACE, Z_HOLDER_TOP)
    bore = cyl(HOLDER_BORE_D, Z_HOLDER_TOP - HOLDER_BORE, Z_HOLDER_TOP + 0.01)
    pocket = cyl(MAG_D + a.FIT, Z_MAG_FACE - 0.01, Z_MAG_FACE + MAG_H)
    return body.cut(bore).cut(pocket).val()


def make_cover():
    """Tapa de motor (misma abrazadera que TapaMotor_V3A) con el vaso de la placa en el eje.

    Se imprime con el fondo sobre la cama: el tope del vaso es un chaflan de 45 grados.
    El tope apoya en la cara trasera del motor, asi el chip queda referido al motor.
    """
    top = x.Z_MOTOR - COVER_TOP_GAP
    floor = Z_COVER_BOT + DECK_T
    body = (cyl(2 * x.COVER_R_OUT, Z_COVER_BOT, top)
            .cut(cyl(2 * x.COVER_R_IN, floor, top)))
    r0 = x.MOTOR_SQ / 2 + x.COVER_RIB_CLEAR
    rib = box(r0, x.COVER_R_IN + 0.5, -x.COVER_RIB_W / 2, x.COVER_RIB_W / 2, BACK + 1.0, x.Z_MOTOR - 3.0)
    for deg in (90, 180, 270):
        body = body.union(x.turned(rib, deg))
    # vaso: pared r 17.3-19 desde el piso hasta la cara del motor, tope conico arriba
    chamfer = CUP_R_IN - STOP_R_IN
    stop = (cq.Workplane("XZ").polyline([(STOP_R_IN, BACK), (CUP_R_OUT, BACK),
                                         (CUP_R_OUT, BACK - chamfer), (CUP_R_IN, BACK - chamfer)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    cup = (cyl(2 * CUP_R_OUT, floor, BACK - chamfer).cut(cyl(2 * CUP_R_IN, floor, BACK)).union(stop))
    ledge = cyl(2 * CUP_R_IN, floor, Z_BOARD_BOT).cut(cyl(2 * LEDGE_R, floor, Z_BOARD_BOT + 0.01))
    body = body.union(cup).union(ledge)
    s = x.COVER_SLIT_W / 2
    for sy in (1, -1):
        y0, y1 = sorted((sy * s, sy * (s + x.EAR_T)))
        body = body.union(box(x.COVER_R_IN, x.EAR_X1, y0, y1, *x.EAR_Z))
    cuts = (box(5.0, x.EAR_X1 + 1, -s, s, Z_COVER_BOT, top)       # abrazadera y salida de cables
            .union(p.cyl(a.polar(a.EAR_HOLE_R, 4, 0.0), x.COVER_NOTCH_D, x.COVER_NOTCH_Z, top))
            .union(cq.Workplane("XZ").workplane(offset=-(s + x.EAR_T)).center(x.EAR_SCREW_X, x.EAR_SCREW_Z)
                   .circle(a.M3_CLEAR / 2).extrude(2 * (s + x.EAR_T))))
    vent = box(x.COVER_R_IN - 1, x.COVER_R_OUT + 1, -x.VENT_W / 2, x.VENT_W / 2, BACK + 2.0,
               x.COVER_NOTCH_Z - 4.0)
    for deg in (90, 180, 270):
        for d in (-x.VENT_DEG, x.VENT_DEG):
            cuts = cuts.union(x.turned(vent, deg + d))
    cap_vent = box(CAP_VENT_R[0], CAP_VENT_R[1], -x.VENT_W / 2, x.VENT_W / 2, Z_COVER_BOT, floor)
    for deg in range(30, 360, 60):
        cuts = cuts.union(x.turned(cap_vent, deg))
    out = body.cut(cuts).val().clean()
    if len(out.Solids()) != 1:
        raise ValueError("la tapa del encoder quedo en varios cuerpos")
    return out


def make_gauge():
    """Galga: apoya en la cara trasera (r 12 a 18) y frena la cara del iman en Z_MAG_FACE."""
    z_bot = Z_MAG_FACE - 2.0
    g = (cyl(GAUGE_D, z_bot, BACK)
         .cut(cyl(2 * (REAR_BOSS_D / 2 + 1.0), BACK - REAR_BOSS_H - 1.0, BACK + 0.01))
         .cut(cyl(HOLDER_D + 0.6, Z_MAG_FACE, BACK + 0.01)))
    return g.val()


def make_jig():
    """Centrador: entra en el tope de la tapa y lleva una ventana a la medida del SOP-8."""
    z_face = Z_BOARD_TOP + JIG_BOSS_LIFT
    stem = cyl(JIG_D, z_face + JIG_BOSS_H, BACK).union(cyl(JIG_FLANGE_D, BACK, BACK + 3.0))
    boss = box(-JIG_BOSS / 2, JIG_BOSS / 2, -JIG_BOSS / 2, JIG_BOSS / 2, z_face, z_face + JIG_BOSS_H)
    window = box(-CHIP_WINDOW[0] / 2, CHIP_WINDOW[0] / 2, -CHIP_WINDOW[1] / 2, CHIP_WINDOW[1] / 2,
                 z_face - 0.01, z_face + JIG_BOSS_H + 0.01)
    sight = cyl(7.5, z_face + JIG_BOSS_H - 0.01, BACK + 3.01)
    return stem.union(boss).cut(window).cut(sight).val()


def hall_frame(deg):
    """Sistema del Hall: x radial, origen en el centro del bolsillo sobre la cara del alojamiento."""
    return rz(deg) * at(HALL_R, 0, a.Z_HOUSING_TOP)


def make_housing(hall_deg):
    pw, pr, ph = HALL_POCKET
    r_out = a.HOUSING_BODY_D / 2
    pocket = box(-pr / 2, pr / 2, -pw / 2, pw / 2, -ph, 0.01)
    slot = box(pr / 2 - 0.01, r_out - HALL_R + 0.01, -LEAD_SLOT_W / 2, LEAD_SLOT_W / 2, -LEAD_SLOT_D, 0.01)
    groove = box(r_out - HALL_R - LEAD_SLOT_D, r_out - HALL_R + 0.01, -LEAD_SLOT_W / 2, LEAD_SLOT_W / 2,
                 LEAD_GROOVE_Z0 - a.Z_HOUSING_TOP, 0.01)
    cut = pocket.union(slot).union(groove).val().moved(hall_frame(hall_deg))
    return a.make_housing().cut(cq.Workplane().add(cut)).val().clean()


def make_flange():
    rx = HALL_R * math.cos(math.radians(ZERO_MAG_DEG))
    ry = HALL_R * math.sin(math.radians(ZERO_MAG_DEG))
    pocket = cyl(ZERO_MAG_D + a.FIT, a.Z_FLANGE_BOT - 0.01, a.Z_FLANGE_BOT + ZERO_MAG_H, rx, ry)
    return a.make_flange().cut(pocket).val().clean()


def make_hall():
    """A3144 en su sistema: cuerpo plano con la cara marcada hacia +z, patas dobladas hacia -z."""
    body = box(-HALL_H / 2, HALL_H / 2, -HALL_W / 2, HALL_W / 2, -HALL_T, 0)
    r_out = a.HOUSING_BODY_D / 2 - HALL_R
    x_down = r_out - LEAD_SLOT_D / 2
    z_lead = -HALL_T / 2
    leads = None
    for k in (-1, 0, 1):
        y = k * HALL_PITCH
        flat = box(HALL_H / 2, x_down + HALL_LEAD_T / 2, y - HALL_LEAD_W / 2, y + HALL_LEAD_W / 2,
                   z_lead - HALL_LEAD_T / 2, z_lead + HALL_LEAD_T / 2)
        down = box(x_down - HALL_LEAD_T / 2, x_down + HALL_LEAD_T / 2, y - HALL_LEAD_W / 2, y + HALL_LEAD_W / 2,
                   LEAD_GROOVE_Z0 - a.Z_HOUSING_TOP + 0.5, z_lead + HALL_LEAD_T / 2)
        leads = flat.union(down) if leads is None else leads.union(flat).union(down)
    return body.union(leads).val()


def zero_magnet_world(flange_loc):
    rx = HALL_R * math.cos(math.radians(ZERO_MAG_DEG))
    ry = HALL_R * math.sin(math.radians(ZERO_MAG_DEG))
    c = cyl(ZERO_MAG_D, a.Z_FLANGE_BOT, a.Z_FLANGE_BOT + ZERO_MAG_H, rx, ry).val().moved(flange_loc).Center()
    return math.degrees(math.atan2(c.y, c.x)), c


# --- Ensamblaje -------------------------------------------------------------------
def build(original_step):
    parts30e, base30e, _profile, _phase = E.build(original_step)
    flange_loc = dict((n, l) for n, _p, l in base30e)["OutputFlange30E_V3A-1"]
    housing_loc = dict((n, l) for n, _p, l in base30e)["BearingHousing30E_V3A-1"]
    world_deg, mag_c = zero_magnet_world(flange_loc)
    # angulo del iman en el sistema del alojamiento: ahi va el Hall
    hc = cq.Vertex.makeVertex(mag_c.x, mag_c.y, a.Z_HOUSING_TOP).moved(housing_loc.inverse).Center()
    hall_deg = math.degrees(math.atan2(hc.y, hc.x))

    replaced = {"BearingHousing30E_V3A": "BearingHousing30M_V3A", "OutputFlange30E_V3A": "OutputFlange30M_V3A"}
    keep = {"Stator30E_V3A", "OutputCarrier30E_V3A", "AnilloPines30E_V3A", "CycloidalGear30_V3A",
            "ShaftCam30_V3A", "BearingSpacer_V3A", "MotorAdapter_V3A", "Bearing26x10x8", "Bearing14x8x4",
            "Bearing6806_2RS", "Pin_4x24_ISO8734", "Screw_M4x25_ISO4762", "Screw_M4x50_ISO4762",
            "Nut_M4_ISO4032", "Screw_M3x8_ISO10642", "Nut_M3_ISO4032"}
    parts = {k: val for k, val in parts30e.items() if k in keep}
    parts.update({
        "BearingHousing30M_V3A": (make_housing(hall_deg), "Impresa",
                                  "Alojamiento de rodamientos con bolsillo del Hall de cero", ""),
        "OutputFlange30M_V3A": (make_flange(), "Impresa", "Brida de salida D62 con iman del cero", ""),
        "TapaMotorEncoder_V3A": (make_cover(), "Impresa",
                                 "Tapa de motor con alojamiento de la placa MT6701 (PETG)", ""),
        "PortaImanMotor_V3A": (make_holder(), "Impresa", "Buje del iman sobre el eje trasero (PETG)", ""),
        "Motor_NEMA17_40D": (make_motor(), "Comprada",
                             "Motor paso a paso NEMA 17 de 40 mm, doble eje D5 (envolvente nominal)",
                             "NEMA ICS 16"),
        "Iman_D8x2_5": (cq.Workplane("XY").circle(MAG_D / 2).extrude(MAG_H).val(), "Comprada",
                        "Iman de neodimio D8 x 2.5 magnetizado diametralmente", ""),
        "Iman_D3x2_axial": (cq.Workplane("XY").circle(ZERO_MAG_D / 2).extrude(ZERO_MAG_H).val(), "Comprada",
                            "Iman de neodimio D3 x 2 magnetizado axialmente (cero)", ""),
        "Hall_A3144_UA": (make_hall(), "Comprada", "Sensor Hall unipolar A3144 (UA) o equivalente", ""),
        "Screw_M3x20_ISO4762": (p.cap_screw("M3", x.EAR_SCREW_L), "Comprada",
                                "Tornillo Allen cabeza cilindrica M3x20", "ISO 4762"),
        "BearingHousing_V3A": (a.make_housing().val(), "Impresa", "Alojamiento de rodamientos de salida", ""),
        "OutputFlange_V3A": (a.make_flange().val(), "Impresa", "Brida de salida D62", ""),
        "TapaMotor_V3A": (x.make_motor_cover().val(), "Impresa", "Tapa de motor con abrazadera (PETG)", ""),
        "Motor_NEMA17_40S": (make_motor(rear=False), "Comprada",
                             "Motor paso a paso NEMA 17 de 40 mm, eje D5 con plano (envolvente nominal)",
                             "NEMA ICS 16"),
    })

    base = []
    for name, part, loc in base30e:
        if part in replaced:
            name, part = name.replace(part, replaced[part]), replaced[part]
        if part in parts:
            base.append((name, part, loc))
    rx = HALL_R * math.cos(math.radians(ZERO_MAG_DEG))
    ry = HALL_R * math.sin(math.radians(ZERO_MAG_DEG))
    base += [
        ("PortaImanMotor_V3A-1", "PortaImanMotor_V3A", cq.Location()),
        ("Iman_D8x2_5-1", "Iman_D8x2_5", at(0, 0, Z_MAG_FACE)),
        ("Iman_D3x2_axial-1", "Iman_D3x2_axial", flange_loc * at(rx, ry, a.Z_FLANGE_BOT)),
        ("Hall_A3144_UA-1", "Hall_A3144_UA", housing_loc * hall_frame(hall_deg)),
        ("Motor_NEMA17_40D-1", "Motor_NEMA17_40D", cq.Location()),
    ]
    return parts, base, world_deg, hall_deg


def version(base, cfg):
    out = []
    for name, part, loc in base:
        if not cfg["encoder"]:
            if part in ENCODER_ONLY:
                continue
            if part in PLAIN:
                name, part = name.replace(part, PLAIN[part]), PLAIN[part]
        if part == "Screw_M4x50_ISO4762":
            loc = at(0, 0, cfg["plate_t"]) * loc
        out.append((name, part, loc))
    cover_part = "TapaMotorEncoder_V3A" if cfg["encoder"] else "TapaMotor_V3A"
    cover = rz(b.COVER_DEG[cfg["joint"]])
    side = x.COVER_SLIT_W / 2 + x.EAR_T
    along_y = cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90.0)
    n_m3 = sum(1 for _n, pt, _l in out if pt == "Nut_M3_ISO4032")
    out += [(f"{cover_part}-1", cover_part, cover),
            ("Screw_M3x20_ISO4762-1", "Screw_M3x20_ISO4762",
             cover * at(x.EAR_SCREW_X, side, x.EAR_SCREW_Z) * along_y),
            (f"Nut_M3_ISO4032-{n_m3 + 1}", "Nut_M3_ISO4032",
             cover * at(x.EAR_SCREW_X, -side - p.NUT["M3"][2], x.EAR_SCREW_Z) * along_y)]
    return out


# --- Verificaciones ---------------------------------------------------------------
def at_cam_angle(inst, theta):
    """Leva a theta; discos y salida donde corresponde (el iman del motor es simetrico)."""
    out = []
    spin = rz(theta - v.CAM_LOWER_DEG)
    _, r1 = v.disc_state(theta, False)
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
        out.append((name, part, loc))
    return out


def check_surroundings(parts, inst, joint):
    """Actuador (con motor y tapa) contra soporte, bicep y antebrazo; la salida da una vuelta."""
    shapes = {n: parts[pt][0].moved(l) for n, pt, l in inst}
    with_output = {n for n, pt, _l in inst if pt in ROTATING}
    ok = True
    for sname, shape, loc, turns in E.surroundings(joint):
        if sname in ("Motor", "TapaMotor"):
            continue                    # ahora son parte del actuador
        for deg in (range(0, 360, 15) if turns else (0,)):
            other = shape.moved(rz(deg) * loc)
            ob = other.BoundingBox()
            for n, s in shapes.items():
                if n.startswith(("Screw_M4x50", "Nut_M4")):
                    continue            # tornillos de las orejas: pasan por la placa vecina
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


def report_encoder(world_deg, hall_deg):
    stack = {
        "cara trasera del motor": BACK,
        "punta del eje trasero (13 mm nominal)": BACK - REAR_SHAFT_L,
        "cara superior del buje": Z_HOLDER_TOP,
        "cara del iman": Z_MAG_FACE,
        "cara del chip (SOP-8 de 1.75)": Z_CHIP,
        "cara de la placa": Z_BOARD_TOP,
        "fondo de la tapa": Z_COVER_BOT,
    }
    print("  encoder en la cola del motor (z):")
    for k, val in stack.items():
        print(f"    {k:38s} {val:7.2f}")
    lo = AIR_GAP + (CHIP_A_MAX - 1.45)
    print(f"  entrehierro: {AIR_GAP:.2f} con SOP-8 de 1.75 y placa de {BOARD_T}; {lo:.2f} con SOP-8 de 1.45;"
          f" {AIR_GAP + BOARD_T - 0.8:.2f} con placa de 0.8 (maximo del MT6701: 2.0)")
    eng = REAR_SHAFT_L - HOLDER_GAP
    print(f"  eje trasero dentro del buje: {eng:.1f} mm (de {7.5 - HOLDER_GAP:.1f} a {HOLDER_BORE:.1f} admitidos)")
    print(f"  largo agregado detras del motor: {x.Z_COVER_BOT - Z_COVER_BOT:.1f} mm respecto de TapaMotor_V3A")
    # campo del iman del cero sobre el Hall (cilindro axial, sobre el eje)
    br = 1.2                     # T, N35 (Br 1.17-1.21)
    zz = a.FLANGE_GAP + 0.5      # luz + profundidad aprox. del elemento bajo la cara marcada
    rr, ll = ZERO_MAG_D / 2, ZERO_MAG_H
    bz = br / 2 * ((zz + ll) / math.hypot(rr, zz + ll) - zz / math.hypot(rr, zz))
    print(f"  cero: iman a {world_deg:.2f} grados en la pose de referencia, Hall a {hall_deg:.2f} grados"
          f" en el alojamiento; campo en el Hall ~{bz * 1e4:.0f} G (N35 a {zz:.1f} mm)")


def main(original_step):
    parts, base, world_deg, hall_deg = build(original_step)
    report_encoder(world_deg, hall_deg)
    print()

    checked = dict(parts)
    for name, make in (("OutputCarrier30E_V3A", E.make_carrier), ("AnilloPines30E_V3A", E.make_ring)):
        checked[name] = (make(E.REAM_D),) + parts[name][1:]

    ok = True
    for asm, cfg in VERSIONS.items():
        inst = version(base, cfg)
        print(f"== {asm}")
        ok &= v.check_assembly(checked, inst, "pose de referencia")
        for deg in (17.0, 120.0, 233.0):
            theta = v.CAM_LOWER_DEG - v.N_LOBES * deg
            spun = dict(checked)
            for motor, rear in (("Motor_NEMA17_40D", True), ("Motor_NEMA17_40S", False)):
                spun[motor] = (make_motor(theta - v.CAM_LOWER_DEG, rear),) + checked[motor][1:]
            ok &= v.check_assembly(spun, at_cam_angle(inst, theta), f"salida a {deg:.0f} grados")
        reducer = [i for i in inst if i[1] in ("Stator30E_V3A", "Pin_4x24_ISO8734", "CycloidalGear30_V3A",
                                               "ShaftCam30_V3A", "Bearing26x10x8", "Bearing14x8x4",
                                               "OutputCarrier30E_V3A", "AnilloPines30E_V3A")]
        for th in (v.CAM_LOWER_DEG + 37.0, v.CAM_LOWER_DEG + 151.0, v.CAM_LOWER_DEG + 263.0):
            ok &= v.check_assembly(checked, at_cam_angle(reducer, th), f"reductor con la leva a {th:.0f} grados")
        ok &= check_surroundings(checked, inst, cfg["joint"])
        cfg["inst"] = inst
    if not ok:
        raise SystemExit("hay interferencias: no se escriben archivos")

    # piezas nuevas en STEP/piezas (fuente comun) y una carpeta autocontenida por version
    parts_dir = R.PIEZAS
    new = ("BearingHousing30M_V3A", "OutputFlange30M_V3A", "TapaMotorEncoder_V3A", "PortaImanMotor_V3A",
           "Motor_NEMA17_40D", "Motor_NEMA17_40S", "Iman_D8x2_5", "Iman_D3x2_axial", "Hall_A3144_UA")
    for name in parts:
        if name in new or not (parts_dir / f"{name}.STEP").exists():
            e.write_step(parts_dir / f"{name}.STEP", {name: parts[name][0]})
    tools = {"GalgaIman_V3A": (make_gauge(), "Galga para pegar el iman del motor"),
             "CentradorChip_V3A": (make_jig(), "Centrador del chip de la placa")}
    for name, (shape, _d) in tools.items():
        e.write_step(parts_dir / f"{name}.STEP", {name: shape})
    macro = (R.SCRIPTS / "ArmarActuador_Carpeta.bas").read_bytes()
    for asm, cfg in VERSIONS.items():
        write_folder(R.ACTUADORES / cfg["joint"] / FOLDER[cfg["encoder"]], asm, cfg, parts,
                     tools if cfg["encoder"] else {}, macro)


def write_folder(folder, asm, cfg, parts, tools, macro):
    """<asm>.STEP, piezas/, BOM.csv, ensamblaje_sw/colocaciones.csv, ArmarActuador.bas y LEEME.md."""
    inst = cfg["inst"]
    (folder / "piezas").mkdir(parents=True, exist_ok=True)
    (folder / "ensamblaje_sw").mkdir(exist_ok=True)
    qty = {}
    for _n, pt, _l in inst:
        qty[pt] = qty.get(pt, 0) + 1
    for name in qty:
        e.write_step(folder / "piezas" / f"{name}.STEP", {name: parts[name][0]})
    for name, (shape, _d) in tools.items():
        e.write_step(folder / "piezas" / f"{name}.STEP", {name: shape})
    e.write_step(folder / f"{asm}.STEP", {k: parts[k][0] for k in qty}, inst, asm)

    rows = sorted(((k, parts[k]) for k in qty), key=lambda kv: (kv[1][1] != "Impresa", kv[0]))
    bom = [[k, desc, qty[k], tipo, norma, f"piezas/{k}.STEP"] for k, (_s, tipo, desc, norma) in rows]
    bom += [[k, d, 1, "Impresa (herramienta)", "", f"piezas/{k}.STEP"] for k, (_s, d) in tools.items()]
    if cfg["encoder"]:
        bom.append(["Sensor_MT6701", f"Placa MT6701 de hasta {BOARD_MAX:.0f} x {BOARD_MAX:.0f} mm", 1,
                    "Comprada (sin modelo)", "", ""])
    with open(folder / "BOM.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Pieza", "Descripcion", "Cantidad", "Tipo", "Norma", "Archivo"])
        for i, r in enumerate(bom, 1):
            w.writerow([i] + r)
    with open(folder / "ensamblaje_sw" / "colocaciones.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ensamblaje", "Instancia", "Componente", "Tipo"]
                   + [f"r{i}" for i in range(9)] + ["tx_mm", "ty_mm", "tz_mm"])
        for n, pt, l in inst:
            w.writerow([asm, n, pt, "pieza"] + [f"{val:.12g}" for val in array_data(l)])
    (folder / "ArmarActuador.bas").write_bytes(macro)
    (folder / "LEEME.md").write_text(readme(asm, cfg, bom), encoding="utf-8")
    print("escrito:", folder, f"({len(inst)} instancias, {len(qty)} piezas)")


def readme(asm, cfg, bom):
    joint = {"Hombro": "hombro, sobre el soporte de banco (placa de 6 mm)",
             "Codo": "codo, sobre el bicep (placa de 8 mm)"}[cfg["joint"]]
    if cfg["encoder"]:
        what = ("Con encoder: MT6701 en la cola del motor (motor de doble eje) y sensor Hall de cero "
                "en la salida.")
        guide = "../../../../docs/guia-v3a30m.md"
    else:
        what = ("Sin encoder: mismo reductor 30:1 con pines de salida de acero; alojamiento, brida y tapa "
                "de motor lisos y motor de un eje. El ángulo sale de contar pasos.")
        guide = "../../../../docs/guia-v3a30e.md"
    lines = [f"# {asm}", "", f"Actuador 30:1 del {joint}.", "", what, "",
             f"Diseño, armado y verificaciones: [{guide.rsplit('/', 1)[1]}]({guide}). "
             "Generado por `STEP/scripts/actuator_v3a30m.py`; no editar a mano.", "",
             "## Contenido", "",
             f"- `{asm}.STEP`: actuador armado (un archivo, para ver sin SolidWorks)",
             "- `piezas/`: un STEP por pieza (para imprimir o para la macro)",
             "- `BOM.csv`: lista de materiales",
             "- `ArmarActuador.bas` + `ensamblaje_sw/colocaciones.csv`: macro de SolidWorks que arma "
             f"`ensamblaje_sw/{asm}.SLDASM`", ""]
    for title, keep in (("Imprimir", lambda t: t == "Impresa"),
                        ("Herramientas (imprimir una vez)", lambda t: t == "Impresa (herramienta)"),
                        ("Comprar", lambda t: t.startswith("Comprada"))):
        sel = [r for r in bom if keep(r[3])]
        if not sel:
            continue
        lines += [f"## {title}", "", "| Pieza | Cant. | Descripción |", "|---|---:|---|"]
        lines += [f"| `{r[0]}` | {r[2]} | {r[1]} |" for r in sel]
        lines.append("")
    lines += ["## SolidWorks", "",
              "1. Herramientas > Macro > Nueva y guardala como `ArmarActuador.swp` en esta carpeta.",
              "2. En el editor VBA: Archivo > Importar archivo > `ArmarActuador.bas`. Borrá el módulo vacío "
              "y ejecutá `main`.",
              "3. La macro crea los SLDPRT en `ensamblaje_sw/piezas/` y el SLDASM en `ensamblaje_sw/`.", ""]
    return "\n".join(lines)

if __name__ == "__main__":
    main(R.original_step())
