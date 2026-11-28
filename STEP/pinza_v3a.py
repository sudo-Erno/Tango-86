"""Pinza paralela de pinon y cremallera para el antebrazo V3A, con servo MG996R.

Genera, junto a este archivo:
    piezas/<Pieza>.STEP     una pieza por archivo
    Pinza_V3A.STEP          ensamblaje (mordazas cerradas) que referencia esas piezas
    BOM_Pinza_V3A.csv       lista de materiales

Uso:
    python pinza_v3a.py

Sistema de la pinza: Z = eje de la muneca, z=0 en la cara de montaje del antebrazo;
las mordazas abren a lo largo de X. El eje del servo queda en x = PINION_X para que las
paredes que sostienen el servo no tapen los tornillos M5 de la interfaz.

Las medidas del MG996R son las nominales de catalogo y cambian entre fabricantes:
medir el servo real antes de imprimir (ver SERVO_*).
"""
import csv
import math
from pathlib import Path

import cadquery as cq

import actuator_v3a_salida as a
import exportar_piezas_v3a as e

FIT = a.FIT

# --- Servo MG996R (nominal de catalogo; confirmar con calibre) ----------------
SERVO_L = 40.7           # cuerpo, a lo largo
SERVO_W = 19.7           # cuerpo, ancho
SERVO_CASE_H = 37.0      # base -> tapa superior
SERVO_SHAFT_H = 42.9     # base -> punta del eje estriado
SERVO_TAB_SPAN = 54.5    # largo total con orejas
SERVO_TAB_Z = 26.8       # base -> cara inferior de las orejas
SERVO_TAB_T = 2.5
SERVO_HOLE_DX = 49.5     # entre agujeros, a lo largo
SERVO_HOLE_DY = 10.0     # entre agujeros, a lo ancho
SERVO_HOLE_D = 4.5
SERVO_SHAFT_OFF = 10.2   # eje de salida -> extremo cercano del cuerpo
SERVO_SHAFT_D = 6.0      # estriado de 25 dientes
SERVO_STALL_NM = (0.92, 1.08)   # 9.4 kg.cm a 4.8 V, 11 kg.cm a 6 V

# --- Tornilleria ---------------------------------------------------------------
# ISO 4762: d, diametro de cabeza, alto de cabeza, hexagono, profundidad del hexagono
CAP = {"M3": (3.0, 5.5, 3.0, 2.5, 1.3), "M5": (5.0, 8.5, 5.0, 4.0, 2.5)}
NUT = {"M3": (3.0, 5.5, 2.4), "M5": (5.0, 8.0, 4.7)}      # ISO 4032: d, entre caras, alto
M3_CLEAR, M5_CLEAR = a.M3_CLEAR, a.M5_CLEAR               # ISO 273 serie media
M3_SLOT_W = NUT["M3"][1] + 0.2                            # ranura para tuerca cautiva
M3_SLOT_H = NUT["M3"][2] + 0.3
M3_SLOT_END = NUT["M3"][1] / math.cos(math.pi / 6) / 2 + 0.15   # fondo de ranura: vertice de la tuerca
M5_CBORE_D = 9.5
DOWEL_D, DOWEL_L = a.TOOL_DOWEL_D, 10.0                   # pasador ISO 2338 5x10

# --- Engranaje -----------------------------------------------------------------
GEAR_M = 1.25
GEAR_Z = 20
GEAR_PA = math.radians(20.0)
PITCH_R = GEAR_M * GEAR_Z / 2          # 12.5
GEAR_PITCH = math.pi * GEAR_M
MESH_GAP = 0.1                         # la cremallera se aleja del pinon
BACKLASH = 0.15                        # se le quita al diente de la cremallera
PINION_FACE = 10.0                     # mas ancho que la cremallera: absorbe +-1.5 de altura del horn
PINION_SEAT = 3.5                      # cabeza del M3 embutida

# --- Geometria general (sistema del pinon: eje del servo en x=0, y=0) ----------
PINION_X = -6.0          # posicion del eje del servo respecto del eje de la muneca
TOOL_X = -PINION_X       # eje de la muneca visto desde el pinon
STROKE = 30.0            # recorrido de cada mordaza -> apertura de 60 mm

BASE_T = 11.0            # deja 5.5 mm bajo la cabeza del M5 y la cabeza queda embutida
M5_SEAT = 5.5
PILOT_DEPTH = 3.0
DOWEL_DEPTH = 6.0
SERVO_GAP = 1.5          # el servo cuelga de las orejas, no apoya en la placa
X_MIN, X_MAX = -36.0, 38.3
RAIL_X = 36.0            # guia y rieles, simetricos respecto del pinon
Y_OUT = 31.0
WALL_Y = 25.3            # cara interior de las paredes laterales
CABLE_W, CABLE_H = 11.0, 12.0
TIE_X, TIE_Y = 28.0, 28.3              # 4 tirantes M3 que cierran riel + guia + base
DECK_GAP = 1.5           # la guia apoya en las paredes, no en las orejas del servo
FLOOR_T = 5.0
FLOOR_HOLE_D = 31.0
RIB_T = 3.0              # nervios que centran la tapa del servo (fijan la distancia entre ejes)
RIB_CLEAR = 0.15

RACK_H = 6.0
RACK_Y_OUT = 24.0
RACK_X0, RACK_X1 = -35.0, 24.0
GROOVE_Y0, GROOVE_Y1, GROOVE_DEPTH = 19.5, 22.5, 2.0
RISER_X0 = 8.0           # arranca fuera del alcance del pinon
RISER_Y0, RISER_Y1 = 11.6, 18.2
RISER_H = 4.5
FINGER_SCREW_X = (11.5, 20.5)
FINGER_SCREW_Y = 14.9
NUT_POCKET = 2.6

RAIL_WALL_Y = 24.3
RAIL_STRIP_Y = 18.6
RAIL_STRIP_T = 3.0
RAIL_PLAY = 0.3          # juego vertical de la cremallera
TONGUE_CLEAR = 0.15
TONGUE_H = 1.8

BRIDGE_T = 8.0
BRIDGE_Y0, BRIDGE_Y_STRIP = -10.0, 10.5
FINGER_T = 8.0
FINGER_W = 20.0
FINGER_L = 40.0
FINGER_SEAT = 2.2        # con M3x16 la punta queda 0.3 mm dentro de la cremallera
GUSSET = 8.0

# --- Alturas derivadas ------------------------------------------------------------
Z_SERVO = BASE_T + SERVO_GAP                       # 12.5 base del servo
Z_TAB = Z_SERVO + SERVO_TAB_Z                      # 39.3 apoyo de las orejas
Z_TAB_TOP = Z_TAB + SERVO_TAB_T                    # 41.8
Z_DECK = Z_TAB_TOP + DECK_GAP                      # 43.3 tope de las paredes laterales
Z_CASE = Z_SERVO + SERVO_CASE_H                    # 49.5
Z_SHAFT = Z_SERVO + SERVO_SHAFT_H                  # 55.4
Z_PINION = Z_SHAFT + 1.6                           # 57.0 cara superior del horn (estimada)
Z_FLOOR = Z_PINION + (PINION_FACE - RACK_H) / 2    # 59.0 piso de las cremalleras
Z_RACK_TOP = Z_FLOOR + RACK_H                      # 65.0
Z_STRIP = Z_RACK_TOP + RAIL_PLAY                   # 65.3
Z_RAIL_TOP = Z_STRIP + RAIL_STRIP_T                # 68.3
Z_BRIDGE = Z_RACK_TOP + RISER_H                    # 69.5
Z_FINGER = Z_BRIDGE + BRIDGE_T                     # 77.5
Z_TIP = Z_FINGER + FINGER_L                        # 117.5

SERVO_X0 = -SERVO_SHAFT_OFF                        # extremo del cuerpo del lado del eje
SERVO_X1 = SERVO_X0 + SERVO_L
SERVO_XC = (SERVO_X0 + SERVO_X1) / 2
SERVO_HOLES = [(SERVO_XC + sx * SERVO_HOLE_DX / 2, sy * SERVO_HOLE_DY / 2)
               for sx in (-1, 1) for sy in (-1, 1)]
TAB_X0 = SERVO_XC - SERVO_TAB_SPAN / 2
TAB_X1 = SERVO_XC + SERVO_TAB_SPAN / 2
WALL_A = (-17.5, SERVO_X0 - 0.3)                   # pared bajo la oreja del lado del eje
WALL_B = (SERVO_X1 + 0.3, X_MAX)
TIE_POINTS = [(sx * TIE_X, sy * TIE_Y) for sx in (-1, 1) for sy in (-1, 1)]
TOOL_BOLTS = [(TOOL_X + x, y) for x, y in a.polar(a.TOOL_BCD / 2, 4, 45.0)]
DOWEL_POINTS = [(TOOL_X + x, y) for x, y in a.polar(a.TOOL_BCD / 2, 4, 0.0)]
SERVO_NUT_Z = Z_TAB - 4.0 - M3_SLOT_H              # piso de la ranura; 4 mm de material encima
TIE_NUT_Z = Z_DECK - 5.4 - M3_SLOT_H
SERVO_SCREW_L, TIE_SCREW_L, FINGER_SCREW_L, PINION_SCREW_L, TOOL_SCREW_L = 10, 35, 16, 12, 16


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(points, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(points).circle(d / 2).extrude(z1 - z0)


def hexagon(af):
    return af / math.cos(math.pi / 6)


def mirror_y(wp):
    return wp.union(wp.mirror("XZ"))


def cap_screw(size, length):
    """ISO 4762: asiento de la cabeza en z=0, vastago hacia -z."""
    d, dk, k, s, t = CAP[size]
    body = (cq.Workplane("XY").circle(dk / 2).extrude(k)
            .union(cq.Workplane("XY").circle(d / 2).extrude(-length)))
    socket = cq.Workplane("XY").workplane(offset=k - t).polygon(6, hexagon(s)).extrude(t)
    return body.cut(socket).val()


def hex_nut(size):
    """ISO 4032: de z=0 a z=m."""
    d, s, m = NUT[size]
    return cq.Workplane("XY").polygon(6, hexagon(s)).circle(d / 2).extrude(m).val()


def make_base():
    """Placa de interfaz ISO 9409-1-31.5-4-M5 y caja abierta que sostiene el servo."""
    body = box(X_MIN, X_MAX, -Y_OUT, Y_OUT, 0, BASE_T)
    body = body.union(mirror_y(box(X_MIN, X_MAX, WALL_Y, Y_OUT, BASE_T, Z_DECK)))
    for x0, x1 in (WALL_A, WALL_B):
        wall = box(x0, x1, -WALL_Y, WALL_Y, BASE_T, Z_TAB)
        body = body.union(wall.cut(box(x0, x1, -CABLE_W / 2, CABLE_W / 2, BASE_T, BASE_T + CABLE_H)))
    # interfaz con el antebrazo: tornillos desde arriba, tuercas en la placa del antebrazo
    cuts = (cyl(TOOL_BOLTS, M5_CLEAR, 0, BASE_T)
            .union(cyl(TOOL_BOLTS, M5_CBORE_D, M5_SEAT, BASE_T))
            .union(cyl([(TOOL_X, 0)], a.TOOL_PILOT_D + FIT, 0, PILOT_DEPTH))
            .union(cyl(DOWEL_POINTS, DOWEL_D + FIT, 0, DOWEL_DEPTH)))
    # orejas del servo: M3 con tuerca cautiva, ranura abierta hacia afuera de cada pared
    cuts = cuts.union(cyl(SERVO_HOLES, M3_CLEAR, Z_TAB - 14.0, Z_TAB))
    for x, y in SERVO_HOLES:
        x0, x1 = (WALL_A[0], x + M3_SLOT_END) if x < 0 else (x - M3_SLOT_END, WALL_B[1])
        cuts = cuts.union(box(x0, x1, y - M3_SLOT_W / 2, y + M3_SLOT_W / 2,
                              SERVO_NUT_Z, SERVO_NUT_Z + M3_SLOT_H))
    # tirantes: tuerca cautiva en las paredes laterales, ranura abierta hacia afuera
    cuts = cuts.union(cyl(TIE_POINTS, M3_CLEAR, Z_DECK - 14.5, Z_DECK))
    for x, y in TIE_POINTS:
        y0, y1 = sorted((math.copysign(Y_OUT, y), y - math.copysign(M3_SLOT_END, y)))
        cuts = cuts.union(box(x - M3_SLOT_W / 2, x + M3_SLOT_W / 2, y0, y1,
                              TIE_NUT_Z, TIE_NUT_Z + M3_SLOT_H))
    return body.cut(cuts)


def make_deck():
    """Guia: piso de las cremalleras; por debajo centra la tapa del servo."""
    z0 = Z_FLOOR - FLOOR_T
    body = box(-RAIL_X, RAIL_X, -Y_OUT, Y_OUT, z0, Z_FLOOR)
    body = body.union(mirror_y(box(-RAIL_X, RAIL_X, WALL_Y, Y_OUT, Z_DECK, z0)))
    y_rib = SERVO_W / 2 + RIB_CLEAR
    ribs = mirror_y(box(SERVO_X0 + 2.0, SERVO_X1 - 2.5, y_rib, y_rib + RIB_T, Z_DECK + 1.0, z0))
    body = body.union(ribs.cut(cyl([(0, 0)], FLOOR_HOLE_D, Z_CASE + 1.0, z0)))
    cuts = cyl([(0, 0)], FLOOR_HOLE_D, z0, Z_FLOOR).union(cyl(TIE_POINTS, M3_CLEAR, Z_DECK, Z_FLOOR))
    return body.cut(cuts)


def make_rail():
    """Riel del lado +Y: pared exterior, ala que retiene la cremallera y lengueta de guia."""
    body = (box(-RAIL_X, RAIL_X, RAIL_WALL_Y, Y_OUT, Z_FLOOR, Z_RAIL_TOP)
            .union(box(-RAIL_X, RAIL_X, RAIL_STRIP_Y, Y_OUT, Z_STRIP, Z_RAIL_TOP))
            .union(box(-RAIL_X, RAIL_X, GROOVE_Y0 + TONGUE_CLEAR, GROOVE_Y1 - TONGUE_CLEAR,
                       Z_STRIP - TONGUE_H, Z_STRIP)))
    return body.cut(cyl([p for p in TIE_POINTS if p[1] > 0], M3_CLEAR, Z_FLOOR, Z_RAIL_TOP))


def rack_outline():
    """Contorno en XY de la cremallera del lado +Y; hueco entre dientes centrado en x=0."""
    y_pitch = PITCH_R + MESH_GAP
    y_root = y_pitch + 1.25 * GEAR_M
    y_tip = y_pitch - GEAR_M
    half = (GEAR_PITCH / 2 - BACKLASH) / 2
    h_root = half + 1.25 * GEAR_M * math.tan(GEAR_PA)
    h_tip = half - GEAR_M * math.tan(GEAR_PA)
    k0 = math.ceil((RACK_X0 + h_root) / GEAR_PITCH - 0.5)
    k1 = math.floor((RACK_X1 - h_root) / GEAR_PITCH - 0.5)
    pts = [(RACK_X0, RACK_Y_OUT), (RACK_X1, RACK_Y_OUT), (RACK_X1, y_root)]
    for k in range(k1, k0 - 1, -1):
        c = (k + 0.5) * GEAR_PITCH
        pts += [(c + h_root, y_root), (c + h_tip, y_tip), (c - h_tip, y_tip), (c - h_root, y_root)]
    pts.append((RACK_X0, y_root))
    return pts


def make_rack():
    """Cremallera del lado +Y con el taco donde se atornilla el dedo (mordaza cerrada)."""
    body = (cq.Workplane("XY").workplane(offset=Z_FLOOR).polyline(rack_outline()).close()
            .extrude(RACK_H))
    body = body.union(box(RISER_X0, RACK_X1, RISER_Y0, RISER_Y1, Z_RACK_TOP, Z_BRIDGE))
    pts = [(x, FINGER_SCREW_Y) for x in FINGER_SCREW_X]
    cuts = (box(RACK_X0, RACK_X1, GROOVE_Y0, GROOVE_Y1, Z_RACK_TOP - GROOVE_DEPTH, Z_RACK_TOP)
            .union(cyl(pts, M3_CLEAR, Z_FLOOR, Z_BRIDGE))
            .union(cq.Workplane("XY").workplane(offset=Z_FLOOR).pushPoints(pts)
                   .polygon(6, hexagon(M3_SLOT_W)).extrude(NUT_POCKET)))
    return body.cut(cuts)


def make_finger(face_x):
    """Dedo atornillado al taco de la cremallera; `face_x` es la cara de agarre."""
    x0 = min(face_x, RISER_X0 - 2.0)
    body = (box(x0, RACK_X1, BRIDGE_Y0, RISER_Y1, Z_BRIDGE, Z_FINGER)
            .union(box(face_x, face_x + FINGER_T, -FINGER_W / 2, FINGER_W / 2, Z_FINGER, Z_TIP)))
    xg = face_x + FINGER_T
    gusset = (cq.Workplane("XZ").workplane(offset=-FINGER_W / 2)
              .moveTo(xg, Z_FINGER).lineTo(xg + GUSSET, Z_FINGER).lineTo(xg, Z_FINGER + GUSSET)
              .close().extrude(FINGER_W))
    pts = [(x, FINGER_SCREW_Y) for x in FINGER_SCREW_X]
    cuts = (cyl(pts, M3_CLEAR, Z_BRIDGE, Z_FINGER)
            .union(cyl(pts, CAP["M3"][1] + 0.7, Z_FINGER - FINGER_SEAT, Z_FINGER)))
    return body.union(gusset).cut(cuts)


def pinion_outline():
    """Perfil de evolvente; un diente centrado en +X (y por lo tanto otro en +Y y en -Y)."""
    rb = PITCH_R * math.cos(GEAR_PA)
    ra = PITCH_R + GEAR_M
    rf = PITCH_R - 1.25 * GEAR_M
    inv = lambda ang: math.tan(ang) - ang
    half = lambda r: math.pi / (2 * GEAR_Z) + inv(GEAR_PA) - inv(math.acos(rb / r))
    radii = [rb + (ra - rb) * i / 8 for i in range(9)]
    pts = []
    for k in range(GEAR_Z):
        c = 2 * math.pi * k / GEAR_Z
        flank = [(rf, half(rb))] + [(r, half(r)) for r in radii]
        for r, h in flank:
            pts.append((r * math.cos(c - h), r * math.sin(c - h)))
        for r, h in reversed(flank):
            pts.append((r * math.cos(c + h), r * math.sin(c + h)))
    return pts


def make_pinion():
    """Pinon m1.25 z20: apoya sobre el horn redondo del servo y lo centra el M3 del eje.

    Los agujeros de arrastre se taladran usando el horn como plantilla.
    """
    body = (cq.Workplane("XY").workplane(offset=Z_PINION).polyline(pinion_outline()).close()
            .extrude(PINION_FACE))
    top = Z_PINION + PINION_FACE
    cuts = (cyl([(0, 0)], M3_CLEAR, Z_PINION, top)
            .union(cyl([(0, 0)], CAP["M3"][1] + 0.7, top - PINION_SEAT, top)))
    return body.cut(cuts)


def make_pilot():
    """Disco centrador entre la placa del antebrazo y la base."""
    return cyl([(TOOL_X, 0)], a.TOOL_PILOT_D - FIT, -5.0, PILOT_DEPTH - 0.3)


def make_servo():
    """Envolvente nominal del MG996R (pieza comprada; turreta y horn no modelados)."""
    body = (box(SERVO_X0, SERVO_X1, -SERVO_W / 2, SERVO_W / 2, Z_SERVO, Z_CASE)
            .union(box(TAB_X0, TAB_X1, -SERVO_W / 2, SERVO_W / 2, Z_TAB, Z_TAB_TOP))
            .union(cyl([(0, 0)], SERVO_SHAFT_D, Z_CASE, Z_SHAFT)))
    return body.cut(cyl(SERVO_HOLES, SERVO_HOLE_D, Z_TAB, Z_TAB_TOP)
                    .union(cyl([(0, 0)], 3.0, Z_SHAFT - 8.0, Z_SHAFT)))


def build():
    """Piezas (forma, tipo, descripcion, norma) e instancias en el sistema del pinon."""
    I = cq.Location()
    half_turn = e.at(0, 0, 0, 180.0)
    parts = {
        "PinzaBase_V3A": (make_base(), "Impresa", "Base con interfaz ISO 9409-1-31.5-4-M5", ""),
        "PinzaGuia_V3A": (make_deck(), "Impresa", "Guia: piso de las cremalleras", ""),
        "PinzaRiel_V3A": (make_rail(), "Impresa", "Riel de retencion de la cremallera", ""),
        "PinzaCremallera_V3A": (make_rack(), "Impresa", "Cremallera m1.25 con taco para el dedo", ""),
        "PinzaDedoA_V3A": (make_finger(TOOL_X), "Impresa", "Dedo del lado +X", ""),
        "PinzaDedoB_V3A": (make_finger(-TOOL_X), "Impresa", "Dedo del lado -X", ""),
        "PinzaPinon_V3A": (make_pinion(), "Impresa", "Pinon m1.25 z20", ""),
        "PinzaCentrador_V3A": (make_pilot(), "Impresa", "Disco centrador D19.9", ""),
        "Servo_MG996R": (make_servo(), "Comprada", "Servo MG996R con horn redondo (envolvente nominal)", ""),
        "Screw_M5x16_ISO4762": (cap_screw("M5", TOOL_SCREW_L), "Comprada", "Tornillo Allen cabeza cilindrica M5x16", "ISO 4762"),
        "Nut_M5_ISO4032": (hex_nut("M5"), "Comprada", "Tuerca hexagonal M5", "ISO 4032"),
        "Screw_M3x10_ISO4762": (cap_screw("M3", SERVO_SCREW_L), "Comprada", "Tornillo Allen cabeza cilindrica M3x10", "ISO 4762"),
        "Screw_M3x12_ISO4762": (cap_screw("M3", PINION_SCREW_L), "Comprada", "Tornillo Allen cabeza cilindrica M3x12", "ISO 4762"),
        "Screw_M3x16_ISO4762": (cap_screw("M3", FINGER_SCREW_L), "Comprada", "Tornillo Allen cabeza cilindrica M3x16", "ISO 4762"),
        "Screw_M3x35_ISO4762": (cap_screw("M3", TIE_SCREW_L), "Comprada", "Tornillo Allen cabeza cilindrica M3x35", "ISO 4762"),
        "Nut_M3_ISO4032": (hex_nut("M3"), "Comprada", "Tuerca hexagonal M3", "ISO 4032"),
        "Pin_5x10_ISO2338": (cyl([(0, 0)], DOWEL_D, 0, DOWEL_L), "Comprada", "Pasador cilindrico 5x10", "ISO 2338"),
    }
    parts = {k: (v[0].val(), *v[1:]) if isinstance(v[0], cq.Workplane) else v for k, v in parts.items()}
    fixed = [
        ("PinzaBase_V3A-1", "PinzaBase_V3A", I), ("PinzaGuia_V3A-1", "PinzaGuia_V3A", I),
        ("PinzaRiel_V3A-1", "PinzaRiel_V3A", I), ("PinzaRiel_V3A-2", "PinzaRiel_V3A", half_turn),
        ("PinzaCentrador_V3A-1", "PinzaCentrador_V3A", I), ("Servo_MG996R-1", "Servo_MG996R", I),
        ("Pin_5x10_ISO2338-1", "Pin_5x10_ISO2338",
         e.at(TOOL_X, a.TOOL_BCD / 2, DOWEL_DEPTH - 0.5 - DOWEL_L)),
    ]
    n3 = 0
    for i, (x, y) in enumerate(TOOL_BOLTS, 1):
        fixed.append((f"Screw_M5x16_ISO4762-{i}", "Screw_M5x16_ISO4762", e.at(x, y, M5_SEAT)))
        fixed.append((f"Nut_M5_ISO4032-{i}", "Nut_M5_ISO4032", e.at(x, y, -a.TOOL_PLATE_T + 0.2)))
    for i, (x, y) in enumerate(SERVO_HOLES, 1):
        n3 += 1
        fixed.append((f"Screw_M3x10_ISO4762-{i}", "Screw_M3x10_ISO4762", e.at(x, y, Z_TAB_TOP)))
        fixed.append((f"Nut_M3_ISO4032-{n3}", "Nut_M3_ISO4032", e.at(x, y, SERVO_NUT_Z + 0.15)))
    for i, (x, y) in enumerate(TIE_POINTS, 1):
        n3 += 1
        fixed.append((f"Screw_M3x35_ISO4762-{i}", "Screw_M3x35_ISO4762", e.at(x, y, Z_RAIL_TOP)))
        fixed.append((f"Nut_M3_ISO4032-{n3}", "Nut_M3_ISO4032", e.at(x, y, TIE_NUT_Z + 0.15, 90.0)))
    # piezas que se mueven: (instancia, pieza, pose cerrada, sentido de apertura en X)
    moving = [("PinzaCremallera_V3A-1", "PinzaCremallera_V3A", I, 1),
              ("PinzaCremallera_V3A-2", "PinzaCremallera_V3A", half_turn, -1),
              ("PinzaDedoA_V3A-1", "PinzaDedoA_V3A", I, 1),
              ("PinzaDedoB_V3A-1", "PinzaDedoB_V3A", half_turn, -1)]
    k = 0
    for loc, sign in ((I, 1), (half_turn, -1)):
        for x in FINGER_SCREW_X:
            k += 1
            n3 += 1
            moving.append((f"Screw_M3x16_ISO4762-{k}", "Screw_M3x16_ISO4762",
                           loc * e.at(x, FINGER_SCREW_Y, Z_FINGER - FINGER_SEAT), sign))
            moving.append((f"Nut_M3_ISO4032-{n3}", "Nut_M3_ISO4032",
                           loc * e.at(x, FINGER_SCREW_Y, Z_FLOOR + 0.2), sign))
    pinion = [("PinzaPinon_V3A-1", "PinzaPinon_V3A", I),
              ("Screw_M3x12_ISO4762-1", "Screw_M3x12_ISO4762",
               e.at(0, 0, Z_PINION + PINION_FACE - PINION_SEAT))]
    return parts, fixed, moving, pinion


def posed(fixed, moving, pinion, travel):
    """Instancias con las mordazas abiertas `travel` mm cada una."""
    turn = e.at(0, 0, 0, -math.degrees(travel / PITCH_R))    # abrir = pinon en sentido horario
    return (fixed + [(n, p, e.at(s * travel, 0, 0) * loc) for n, p, loc, s in moving]
            + [(n, p, turn * loc) for n, p, loc in pinion])


def check(parts, inst, label, extra=None):
    """Interferencias de todos contra todos; `extra` agrega cuerpos ajenos (antebrazo)."""
    shapes = {n: parts[p][0].moved(loc) for n, p, loc in inst}
    shapes.update(extra or {})
    names = list(shapes)
    boxes = {n: shapes[n].BoundingBox() for n in names}
    fastener = lambda n: n.startswith(("Screw_", "Nut_", "Pin_"))
    ok = True
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            if fastener(p) and fastener(q):
                continue
            A, B = boxes[p], boxes[q]
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin):
                continue
            v = shapes[p].intersect(shapes[q]).Volume()
            if v > 0.05 and (fastener(p) or fastener(q)) and v < 0.6:
                print(f"  contacto sin juego {p} / {q}: {v:.3f} mm3")     # rosca o pasador a medida
            elif v > 0.05:
                ok = False
                print(f"  INTERFERENCIA ({label}) {p} / {q}: {v:.3f} mm3")
    print(f"  {label}: sin interferencias" if ok else f"  {label}: REVISAR")
    return ok


def main():
    out_dir = Path(__file__).resolve().parent
    parts_dir = out_dir / "piezas"
    parts_dir.mkdir(exist_ok=True)
    parts, fixed, moving, pinion = build()

    # pinza montada en el antebrazo: Z de la pinza = +X del antebrazo, X de la pinza = +Y
    to_tool = e.at(PINION_X, 0, 0)
    mount = cq.Location(cq.Plane(origin=(a.FOREARM_L, 0, a.Z_FLANGE_TOP + a.TOOL_AXIS_DZ),
                                 xDir=(0, 1, 0), normal=(1, 0, 0)))
    forearm = {"Antebrazo_V3A": a.make_forearm().val().moved((mount * to_tool).inverse)}
    steps = 8
    for i in range(steps + 1):
        travel = STROKE * i / steps
        check(parts, posed(fixed, moving, pinion, travel), f"apertura {2 * travel:.1f} mm",
              forearm if i in (0, steps) else None)

    angle = math.degrees(STROKE / PITCH_R)
    print(f"  giro del servo para abrir {2 * STROKE:.0f} mm: {angle:.1f} grados")
    for volts, torque in zip((4.8, 6.0), SERVO_STALL_NM):
        print(f"  fuerza de cierre en bloqueo a {volts} V: {torque / (2 * PITCH_R / 1000):.0f} N por mordaza")
    printed = sum(s.Volume() * q for n, (s, tipo, *_r) in parts.items() if tipo == "Impresa"
                  for q in [sum(1 for _i, p, *_l in fixed + moving + pinion if p == n)])
    print(f"  volumen impreso: {printed / 1000:.0f} cm3 ({printed * 1.24e-3:.0f} g macizo en PLA)")

    inst = [(n, p, to_tool * loc) for n, p, loc in posed(fixed, moving, pinion, 0.0)]
    for name, (shape, *_rest) in parts.items():
        e.write_step(parts_dir / f"{name}.STEP", {name: shape})
    e.write_step(out_dir / "Pinza_V3A.STEP", {k: v[0] for k, v in parts.items()}, inst, "Pinza_V3A")
    qty = {}
    for _name, part, _loc in inst:
        qty[part] = qty.get(part, 0) + 1
    with open(out_dir / "BOM_Pinza_V3A.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Pieza", "Descripcion", "Cantidad", "Tipo", "Norma", "Archivo"])
        for i, (name, (_shape, tipo, desc, norma)) in enumerate(parts.items(), 1):
            w.writerow([i, name, desc, qty[name], tipo, norma, f"piezas/{name}.STEP"])
    print(f"escrito: {len(parts)} piezas en {parts_dir}")
    print("escrito:", out_dir / "Pinza_V3A.STEP", f"({len(inst)} instancias)")
    print("escrito:", out_dir / "BOM_Pinza_V3A.csv")


if __name__ == "__main__":
    main()
