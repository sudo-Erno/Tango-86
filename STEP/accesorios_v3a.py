"""Accesorios del brazo V3A: tapa de motor y tapas del canal de cables.

Las piezas se construyen en su sistema local; exportar_brazo_v3a.py las coloca.

    Motor_NEMA17_40     envolvente nominal del motor (pieza comprada), en el sistema del actuador
    TapaMotor_V3A       funda con abrazadera sobre el cuerpo del motor (imprimir en PETG)
    CanalBicep_V3A      tapa que se calza a presion sobre un nervio del bicep
    CanalAntebrazo_V3A  idem sobre el nervio -Y del antebrazo
"""
import math

import cadquery as cq

import actuator_v3a_salida as a
import pinza_v3a as p

# --- Motor NEMA 17 (nominal; confirmar el largo y el eje con calibre) -----------
MOTOR_SQ = 42.3
MOTOR_L = 40.0
MOTOR_SHAFT_L = 24.0     # desde la cara de montaje
MOTOR_FLAT_L = 15.0      # largo del plano, desde la punta
MOTOR_PILOT_H = 2.0
MOTOR_THREAD_DEPTH = 4.5
Z_MOTOR = a.Z_STATOR_BOT - a.MOTOR_PLATE_T          # -8 cara de montaje
Z_MOTOR_BACK = Z_MOTOR - MOTOR_L                    # -48

# --- Tapa de motor ---------------------------------------------------------------
COVER_R_IN = 31.0        # libra la diagonal del motor sin chaflanes (30.6 con juego)
COVER_R_OUT = a.MOTOR_PLATE_R                       # al ras de la base del actuador
COVER_TOP_GAP = 0.3
COVER_BACK_GAP = 6.0     # lugar para doblar los cables detras del motor
COVER_CAP_T = 2.0
COVER_RIB_W = 6.0
COVER_RIB_CLEAR = 0.15   # la abrazadera cierra este juego
COVER_SLIT_W = 6.0       # corte de la abrazadera y salida del cable
COVER_NOTCH_D = 9.5      # libra tuerca M4 y punta del tornillo de oreja
COVER_NOTCH_Z = -18.0
EAR_T, EAR_X0, EAR_X1 = 4.0, 33.0, 42.0
EAR_Z = (-38.0, -26.0)
EAR_SCREW_X, EAR_SCREW_Z = 38.0, -32.0
EAR_SCREW_L = 20.0
VENT_W, VENT_DEG = 3.0, 14.0
Z_COVER_TOP = Z_MOTOR - COVER_TOP_GAP
Z_COVER_FLOOR = Z_MOTOR_BACK - COVER_BACK_GAP
Z_COVER_BOT = Z_COVER_FLOOR - COVER_CAP_T

# --- Canal de cables: perfil que abraza un nervio de 4 x 10 ----------------------
DUCT_WALL = 1.6
DUCT_W = 12.0            # ancho libre junto al nervio
DUCT_NIB_T, DUCT_NIB_H = 1.2, 4.0
DUCT_LIP_H = 5.0
DUCT_FLOOR_GAP = 0.2
BICEP_DUCT_ENDS = (4.0, 8.0)       # recorte en hombro (cabeza de tornillo) y codo (brida que gira)
FOREARM_DUCT_EXTRA = 40.0          # tramo sin labio, junto a la cartela que sube


def box(x0, x1, y0, y1, z0, z1):
    return p.box(x0, x1, y0, y1, z0, z1)


def turned(wp, deg):
    return wp.rotate((0, 0, 0), (0, 0, 1), deg)


def make_motor():
    """Envolvente del NEMA 17 de 40 mm montado en el adaptador (sistema del actuador)."""
    h = MOTOR_SQ / 2
    body = (box(-h, h, -h, h, Z_MOTOR_BACK, Z_MOTOR)
            .union(p.cyl([(0, 0)], a.MOTOR_PILOT_D, Z_MOTOR, Z_MOTOR + MOTOR_PILOT_H))
            .union(p.cyl([(0, 0)], a.SHAFT_D, Z_MOTOR, Z_MOTOR + MOTOR_SHAFT_L)))
    tip = Z_MOTOR + MOTOR_SHAFT_L
    flat = a.SHAFT_ACROSS_FLAT - a.SHAFT_D / 2
    cut = turned(box(flat, a.SHAFT_D, -a.SHAFT_D, a.SHAFT_D, tip - MOTOR_FLAT_L, tip), a.CAM_FLAT_DEG)
    q = a.MOTOR_HOLE_SQ / 2
    holes = p.cyl([(q, q), (-q, q), (-q, -q), (q, -q)], 3.0, Z_MOTOR - MOTOR_THREAD_DEPTH, Z_MOTOR)
    return body.cut(cut).cut(holes)


def make_motor_cover():
    """Funda del motor: tubo con fondo, 3 nervios sobre las caras del motor y abrazadera en +X.

    Se imprime con el fondo sobre la cama, sin soportes.
    """
    body = (p.cyl([(0, 0)], 2 * COVER_R_OUT, Z_COVER_BOT, Z_COVER_TOP)
            .cut(p.cyl([(0, 0)], 2 * COVER_R_IN, Z_COVER_FLOOR, Z_COVER_TOP)))
    r0 = MOTOR_SQ / 2 + COVER_RIB_CLEAR
    rib = box(r0, COVER_R_IN + 0.5, -COVER_RIB_W / 2, COVER_RIB_W / 2, Z_MOTOR_BACK + 1.0, Z_MOTOR - 3.0)
    for deg in (90, 180, 270):
        body = body.union(turned(rib, deg))
    s = COVER_SLIT_W / 2
    for sy in (1, -1):
        y0, y1 = sorted((sy * s, sy * (s + EAR_T)))
        body = body.union(box(COVER_R_IN, EAR_X1, y0, y1, *EAR_Z))
    cuts = (box(5.0, EAR_X1 + 1, -s, s, Z_COVER_BOT, Z_COVER_TOP)
            .union(p.cyl(a.polar(a.EAR_HOLE_R, 4, 0.0), COVER_NOTCH_D, COVER_NOTCH_Z, Z_COVER_TOP))
            .union(cq.Workplane("XZ").workplane(offset=-(s + EAR_T)).center(EAR_SCREW_X, EAR_SCREW_Z)
                   .circle(a.M3_CLEAR / 2).extrude(2 * (s + EAR_T))))
    vent = box(COVER_R_IN - 1, COVER_R_OUT + 1, -VENT_W / 2, VENT_W / 2, Z_MOTOR_BACK + 2.0, COVER_NOTCH_Z - 4.0)
    for deg in (90, 180, 270):
        for d in (-VENT_DEG, VENT_DEG):
            cuts = cuts.union(turned(vent, deg + d))
    cap_vent = box(10.0, 26.0, -VENT_W / 2, VENT_W / 2, Z_COVER_BOT, Z_COVER_FLOOR)
    for deg in range(30, 360, 60):
        cuts = cuts.union(turned(cap_vent, deg))
    return body.cut(cuts)


def duct_profile(s0, s1, with_lip=True):
    """Tramo de tapa: s a lo largo del nervio, u hacia adentro, w desde la placa."""
    top = a.BICEP_RIB_H + DUCT_WALL
    u_in = a.BICEP_RIB_T + DUCT_NIB_T + DUCT_W
    u0 = -DUCT_WALL if with_lip else a.BICEP_RIB_T + 0.2
    body = (box(s0, s1, u0, u_in + DUCT_WALL, a.BICEP_RIB_H, top)
            .union(box(s0, s1, u_in, u_in + DUCT_WALL, DUCT_FLOOR_GAP, a.BICEP_RIB_H)))
    if with_lip:
        body = (body.union(box(s0, s1, -DUCT_WALL, 0, a.BICEP_RIB_H - DUCT_LIP_H, a.BICEP_RIB_H))
                .union(box(s0, s1, a.BICEP_RIB_T, a.BICEP_RIB_T + DUCT_NIB_T,
                           a.BICEP_RIB_H - DUCT_NIB_H, a.BICEP_RIB_H)))
    return body


def bicep_rib_frame():
    """Nervio del lado -Y del bicep: origen, direccion y largo (sistema del bicep)."""
    r1, r2, L = a.FLANGE_D / 2, a.BENCH_PLATE_R, a.BICEP_L
    phi = math.acos((r1 - r2) / L)
    c, sn = math.cos(phi), math.sin(phi)
    d = a.BICEP_RIB_INSET
    origin = (r1 * c + d * sn, -(r1 * sn - d * c), a.Z_FLANGE_TOP + a.BICEP_T)
    return cq.Location(cq.Plane(origin=origin, xDir=(sn, c, 0), normal=(0, 0, 1))), L * sn - 2 * d


def make_bicep_duct():
    _loc, length = bicep_rib_frame()
    return duct_profile(BICEP_DUCT_ENDS[0], length - BICEP_DUCT_ENDS[1])


def forearm_rib_frame():
    origin = (a.FOREARM_RIB_X0, -a.TOOL_PLATE_W / 2, a.Z_FLANGE_TOP + a.FOREARM_T)
    straight = a.FOREARM_L - a.TOOL_PLATE_T - a.FOREARM_GUSSET_L - a.FOREARM_RIB_X0
    return cq.Location(cq.Plane(origin=origin, xDir=(1, 0, 0), normal=(0, 0, 1))), straight


def make_forearm_duct():
    _loc, straight = forearm_rib_frame()
    return duct_profile(0.0, straight).union(duct_profile(straight, straight + FOREARM_DUCT_EXTRA, False))
