"""ActuatorV3A - salida con brida externa y dos rodamientos 6806 (opcion A).

Genera las piezas nuevas que reemplazan a Output, TopStator y al rodamiento
14x8x4 superior de ActuatorV3. Todas quedan en el sistema de coordenadas del
ensamblaje original (eje Z = eje del actuador, z=24 = cara superior del Stator).

Uso:
    python actuator_v3a_salida.py [../fuente/ActuatorV3.STEP]

Escribe sus verificaciones en STEP/legado/V3A_salida/ (las piezas finales salen de
exportar_piezas_v3a.py y exportar_brazo_v3a.py).

Con el STEP original como argumento tambien verifica interferencias contra las
piezas que se conservan. Requiere CadQuery (pip install cadquery). Unidades: mm.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

import rutas as R

# --- Datos tomados de ActuatorV3.STEP (no cambiar sin cambiar el reductor) ---
Z_STATOR_TOP = 24.0      # cara superior del Stator
Z_PLATE_BOT = 21.0       # cara inferior del plato de salida (disco superior termina en z=20)
PLATE_D = 42.0           # plato de pines
PLATE_T = 2.0
PIN_D = 4.0              # pines de salida (agujeros del disco: D6, excentricidad 1)
PIN_R = 18.0             # radio del circulo de pines
PIN_N = 6
PIN_Z_END = 3.0          # extremo libre de los pines
PIN_FILLET = 1.0         # radio de acuerdo en la raiz del pin
PLATE_HOLE_D = 4.0       # 6 agujeros del plato original, intercalados con los pines
# Pose de los discos. En el STEP original los agujeros D6 del disco inferior
# quedan a 52.181 grados (mod 60) y los del superior a 27.118: los pines no
# pueden atravesar los dos. Se deja el inferior como esta y se gira el superior
# 14 dientes (14 x 360/19) menos 0.20 grados, que lo alinea y sigue engranando.
POSE_DEG = 52.181 - 30.0                 # giro del porta-pines (pines a 30 + 60k)
UPPER_DISC_ROT = 14 * 360.0 / 19 - 0.20
ORIGINAL_SOLIDS = 88
# solidos del STEP original, en el orden en que se importan
ORIGINAL_GROUPS = {
    "Stator": range(0, 22),
    "Bearing26x10x8_L": range(22, 33),
    "CycloidalGear_L": range(33, 34),
    "ShaftCam": range(34, 36),
    "Bearing14x8x4": range(36, 55),
    "CycloidalGear_U": range(55, 56),
    "Bearing26x10x8_U": range(56, 67),
}
UPPER_GROUPS = ("CycloidalGear_U", "Bearing26x10x8_U")

# --- Arrastre de la leva: plano para eje NEMA 17 tipo D ---------------------
# El agujero original es redondo (D5.1). Se rellena un segmento para formar el
# plano, solo desde z=4 hacia arriba: abajo queda redondo por si el plano del
# eje no llega hasta la cara del motor (cara del motor en z=-8 con el adaptador).
SHAFT_D = 5.0
SHAFT_ACROSS_FLAT = 4.5  # medida del eje sobre el plano (tipica; confirmar con calibre)
CAM_BORE_D = 5.1
CAM_FLAT_Z0 = 4.0
CAM_Z_TOP = 20.0
CAM_FLAT_DEG = 100.218   # hacia la excentrica inferior
STATOR_BODY_R = 33.65    # radio exterior del cuerpo del Stator
EAR_HOLE_R = 36.06       # radio de los 4 tornillos M4 de las orejas

# --- Ajuste de impresion: mismo criterio que el modelo original -------------
# (alojamientos 14.1 y 26.1 para rodamientos 14 y 26; ejes 7.9 para d=8)
FIT = 0.1

# --- Rodamiento 6806-2RS (ISO 15, serie 18): d x D x B = 30 x 42 x 7 --------
BRG_d, BRG_D, BRG_B = 30.0, 42.0, 7.0
BRG_DA_MIN = 32.0        # diametro minimo de apoyo del aro interior
BRG_DA_MAX = 40.0        # diametro maximo de apoyo del aro exterior

# --- Tornilleria M4 ---------------------------------------------------------
M4_CLEAR = 4.5           # ISO 273, serie media
M4_HEAD_D = 7.0          # ISO 4762
M4_CBORE_D = 8.0
M4_NUT_AF = 7.0          # ISO 4032, entre caras
M4_NUT_H = 3.2
NUT_POCKET_AF = M4_NUT_AF + 0.2
NUT_POCKET_DEPTH = 3.4

# --- Parametros de diseno ---------------------------------------------------
SHOULDER_D = 32.0        # apoyo del aro interior en el porta-pines (= da min)
SHOULDER_H = 2.0
RIB_T = 3.0              # nervio entre rodamientos (apoyo de aros exteriores)
RIB_BORE_D = 38.0        # < Da max 40, libre del aro interior
HOUSING_BASE_T = 4.0     # brida de fijacion al Stator
HOUSING_BODY_D = 54.0    # pared de 6 mm alrededor del rodamiento
LUG_R = 5.0              # orejas alrededor de los tornillos M4
HUB_BOLT_R = 9.0         # 4 x M4 que unen brida y porta-pines
HUB_BOLT_N = 4
HUB_END_GAP = 0.5        # el cubo queda corto para que la brida apriete el aro
CLAMP_D = 33.0           # tetones de apriete sobre el aro interior
FLANGE_GAP = 1.0         # luz entre brida giratoria y alojamiento
FLANGE_D = 62.0
FLANGE_T = 8.0
FLANGE_CBORE_DEPTH = 5.0
LINK_BOLT_R = 25.0       # 6 x M4 para atornillar el eslabon (circulo D50)
LINK_BOLT_N = 6
SHAFT_RELIEF_D = 7.0     # alivio para la punta del eje del motor (D5)
SHAFT_RELIEF_DEPTH = 6.0

# --- Eslabon (se atornilla a la brida con 6 x M4x16) -------------------------
LINK_L = 200.0           # eje de la articulacion -> agujero de carga
LINK_T = 8.0             # espesor; con M4x16 la punta queda al ras bajo la brida
LINK_TIP_R = 10.0
LINK_LOAD_HOLE_D = 6.6   # ISO 273 serie media para M6 (gancho o cancamo de carga)

# --- Bicep: brida del hombro -> alojamiento del actuador del codo -----------
# Ejes de hombro y codo paralelos; ambos motores quedan del mismo lado.
BICEP_L = 200.0          # distancia entre ejes hombro-codo
BICEP_T = 8.0            # igual que el eslabon: M4x16 al ras en la brida del hombro
BICEP_RIB_H = 10.0       # nervios de borde, del lado de la salida del codo
BICEP_RIB_T = 4.0
BICEP_RIB_INSET = 15.0   # los nervios arrancan lejos de los tornillos de cada extremo

# --- Antebrazo: brida del codo -> interfaz de pinza -------------------------
# Interfaz de herramienta ISO 9409-1-31.5-4-M5 (lado robot), eje de la pinza
# a lo largo del antebrazo. Tuercas M5 cautivas en lugar de rosca en el plastico.
FOREARM_L = 200.0        # eje del codo -> cara de montaje de la pinza
FOREARM_T = 8.0          # igual que el eslabon: M4x16 al ras en la brida del codo
TOOL_BCD = 31.5          # ISO 9409-1, tamano 31.5
TOOL_PILOT_D = 20.0      # centrador d2 (H7 en la norma)
TOOL_DOWEL_D = 5.0       # pasador sobre el circulo de tornillos
M5_CLEAR = 5.5           # ISO 273 serie media
M5_NUT_AF = 8.0          # ISO 4032
M5_NUT_H = 4.7
TOOL_PLATE_T = 10.0      # deja 5.1 mm de material bajo la tuerca
TOOL_PLATE_W = 44.0      # la brida de herramienta de la norma es D40
TOOL_PLATE_H = 48.0
TOOL_AXIS_DZ = 26.0      # eje de la pinza sobre la cara trasera del antebrazo
FOREARM_RIB_T = 4.0
FOREARM_RIB_H = 10.0
FOREARM_RIB_X0 = 40.0    # arranque de los nervios, pasado el disco de la brida
FOREARM_GUSSET_L = 60.0  # tramo en que el nervio sube hasta el tope de la placa
FOREARM_SLOT_X = (172.0, 182.0)   # paso del cable del servo por la cartela del lado -Y
FOREARM_SLOT_H = 5.0

# --- Adaptador de motor NEMA 17 ----------------------------------------------
# El Stator no trae el patron del motor, y el resalte D22 x 2 del NEMA 17
# chocaria con la leva y el rodamiento, que llegan al ras de la base (z=-3).
# El adaptador se atornilla al motor (4 x M3 avellanados) y queda apretado
# bajo el Stator por los 4 M4 de las orejas, que pasan a ser pasantes.
Z_STATOR_BOT = -3.0
MOTOR_PLATE_T = 5.0
MOTOR_HOLE_SQ = 31.0     # NEMA 17: 4 x M3 en cuadrado de 31 mm
MOTOR_PILOT_D = 22.0     # NEMA 17: resalte de centrado D22 x 2
M3_CLEAR = 3.4           # ISO 273 serie media
M3_CSK_D = 6.8           # ISO 10642, cabeza avellanada a 90 grados
MOTOR_PLATE_R = 33.5     # radio de la base del Stator

# --- Soporte de banco (eje del actuador horizontal, "abajo" = -Y) -----------
# Placa vertical sobre las orejas del alojamiento, sujeta con los mismos 4 M4
# (pasan a M4x25: placa 6 + oreja 4 + oreja del Stator 10 + tuerca 3.2).
BENCH_PLATE_T = 6.0
BENCH_BORE_D = 56.0      # libra el cuerpo D54 del alojamiento
BENCH_PLATE_R = 46.0     # contorno superior, 5 mm por fuera de las orejas
BENCH_W = 100.0          # ancho de placa y pie
BENCH_AXIS_H = 70.0      # altura del eje sobre el banco
BENCH_FOOT_T = 8.0
BENCH_FOOT_L = 90.0      # el pie va hacia atras (lado motor); frente al ras de la placa
BENCH_GUSSET_T = 6.0
BENCH_HOLE_D = 6.6       # ISO 273 serie media para M6
BENCH_HOLE_X = 35.0
BENCH_HOLE_Z = (-14.0, -44.0)

# --- Cotas derivadas (z en el ensamblaje) -----------------------------------
Z_PLATE_TOP = Z_PLATE_BOT + PLATE_T                 # 23
Z_BRG_A = Z_PLATE_TOP + SHOULDER_H                  # 25  rodamiento inferior
Z_RIB = Z_BRG_A + BRG_B                             # 32
Z_BRG_B = Z_RIB + RIB_T                             # 35  rodamiento superior
Z_HOUSING_TOP = Z_BRG_B + BRG_B                     # 42
Z_HUB_TOP = Z_HOUSING_TOP - HUB_END_GAP             # 41.5
Z_FLANGE_BOT = Z_HOUSING_TOP + FLANGE_GAP           # 43
Z_FLANGE_TOP = Z_FLANGE_BOT + FLANGE_T              # 51


def polar(r, n, start_deg=0.0):
    return [(r * math.cos(math.radians(start_deg + i * 360.0 / n)),
             r * math.sin(math.radians(start_deg + i * 360.0 / n))) for i in range(n)]


def hex_pocket(points, z, depth, up=True):
    """Prismas hexagonales (alojamiento de tuerca M4) que arrancan en z."""
    wp = cq.Workplane("XY").workplane(offset=z if up else z - depth)
    return wp.pushPoints(points).polygon(6, NUT_POCKET_AF / math.cos(math.pi / 6)).extrude(depth)


def make_carrier():
    """Porta-pines: plato + 6 pines + cubo para los rodamientos."""
    body = (cq.Workplane("XY").workplane(offset=Z_PLATE_BOT)
            .circle(PLATE_D / 2).extrude(PLATE_T)
            .faces(">Z").workplane().circle(SHOULDER_D / 2).extrude(SHOULDER_H)
            .faces(">Z").workplane().circle((BRG_d - FIT) / 2).extrude(Z_HUB_TOP - Z_BRG_A))
    # pin con acuerdo en la raiz, por revolucion
    r = PIN_D / 2
    f = PIN_FILLET
    k = f * (1 - math.sqrt(0.5))
    pin = (cq.Workplane("XZ").moveTo(0, PIN_Z_END).lineTo(r, PIN_Z_END)
           .lineTo(r, Z_PLATE_BOT - f)
           .threePointArc((r + k, Z_PLATE_BOT - k), (r + f, Z_PLATE_BOT))
           .lineTo(0, Z_PLATE_BOT).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    for x, y in polar(PIN_R, PIN_N, 30.0):
        body = body.union(pin.translate((x, y, 0)))
    # agujeros del plato original (misma posicion y diametro)
    holes = (cq.Workplane("XY").workplane(offset=Z_PLATE_BOT)
             .pushPoints(polar(PIN_R, PIN_N, 0.0)).circle(PLATE_HOLE_D / 2).extrude(PLATE_T))
    bolts = polar(HUB_BOLT_R, HUB_BOLT_N, 45.0)
    bolt_holes = (cq.Workplane("XY").workplane(offset=Z_PLATE_BOT)
                  .pushPoints(bolts).circle(M4_CLEAR / 2).extrude(Z_HUB_TOP - Z_PLATE_BOT))
    relief = (cq.Workplane("XY").workplane(offset=Z_PLATE_BOT)
              .circle(SHAFT_RELIEF_D / 2).extrude(SHAFT_RELIEF_DEPTH))
    return (body.cut(holes).cut(bolt_holes).cut(relief)
            .cut(hex_pocket(bolts, Z_PLATE_BOT, NUT_POCKET_DEPTH)))


def make_housing():
    """Alojamiento de rodamientos: reemplaza a TopStator."""
    ears = polar(EAR_HOLE_R, 4, 0.0)
    base = cq.Workplane("XY").workplane(offset=Z_STATOR_TOP).circle(STATOR_BODY_R).extrude(HOUSING_BASE_T)
    lugs = (cq.Workplane("XY").workplane(offset=Z_STATOR_TOP)
            .pushPoints(ears).circle(LUG_R).extrude(HOUSING_BASE_T))
    body = (cq.Workplane("XY").workplane(offset=Z_STATOR_TOP)
            .circle(HOUSING_BODY_D / 2).extrude(Z_HOUSING_TOP - Z_STATOR_TOP))
    h = base.union(lugs).union(body)
    seat_d = BRG_D + FIT
    lower = cq.Workplane("XY").workplane(offset=Z_STATOR_TOP).circle(seat_d / 2).extrude(Z_RIB - Z_STATOR_TOP)
    rib = cq.Workplane("XY").workplane(offset=Z_RIB).circle(RIB_BORE_D / 2).extrude(RIB_T)
    upper = cq.Workplane("XY").workplane(offset=Z_BRG_B).circle(seat_d / 2).extrude(BRG_B)
    ear_holes = (cq.Workplane("XY").workplane(offset=Z_STATOR_TOP)
                 .pushPoints(ears).circle(M4_CLEAR / 2).extrude(HOUSING_BASE_T))
    return h.cut(lower).cut(rib).cut(upper).cut(ear_holes)


def make_spacer():
    """Separador entre aros interiores, misma altura que el nervio."""
    return (cq.Workplane("XY").workplane(offset=Z_RIB)
            .circle(CLAMP_D / 2).circle((BRG_d + FIT) / 2).extrude(RIB_T))


def make_flange():
    """Brida de salida: aprieta los aros interiores y recibe el eslabon."""
    f = (cq.Workplane("XY").workplane(offset=Z_HOUSING_TOP)
         .circle(CLAMP_D / 2).extrude(FLANGE_GAP)
         .faces(">Z").workplane().circle(FLANGE_D / 2).extrude(FLANGE_T))
    hub = polar(HUB_BOLT_R, HUB_BOLT_N, 45.0)
    hub_holes = (cq.Workplane("XY").workplane(offset=Z_HOUSING_TOP)
                 .pushPoints(hub).circle(M4_CLEAR / 2).extrude(FLANGE_GAP + FLANGE_T))
    cbores = (cq.Workplane("XY").workplane(offset=Z_FLANGE_TOP - FLANGE_CBORE_DEPTH)
              .pushPoints(hub).circle(M4_CBORE_D / 2).extrude(FLANGE_CBORE_DEPTH))
    link = polar(LINK_BOLT_R, LINK_BOLT_N, 0.0)
    link_holes = (cq.Workplane("XY").workplane(offset=Z_FLANGE_BOT)
                  .pushPoints(link).circle(M4_CLEAR / 2).extrude(FLANGE_T))
    return (f.cut(hub_holes).cut(cbores).cut(link_holes)
            .cut(hex_pocket(link, Z_FLANGE_BOT, NUT_POCKET_DEPTH)))


def make_link():
    """Eslabon plano: disco sobre la brida y viga conica hasta el agujero de carga."""
    # contorno: dos circulos unidos por sus tangentes exteriores
    r1, r2 = FLANGE_D / 2, LINK_TIP_R
    phi = math.acos((r1 - r2) / LINK_L)
    c, sn = math.cos(phi), math.sin(phi)
    link = (cq.Workplane("XY").workplane(offset=Z_FLANGE_TOP)
            .moveTo(r1 * c, r1 * sn)
            .threePointArc((-r1, 0), (r1 * c, -r1 * sn))
            .lineTo(LINK_L + r2 * c, -r2 * sn)
            .threePointArc((LINK_L + r2, 0), (LINK_L + r2 * c, r2 * sn))
            .close().extrude(LINK_T))
    holes = (cq.Workplane("XY").workplane(offset=Z_FLANGE_TOP)
             .pushPoints(polar(LINK_BOLT_R, LINK_BOLT_N, 0.0)).circle(M4_CLEAR / 2).extrude(LINK_T))
    load = (cq.Workplane("XY").workplane(offset=Z_FLANGE_TOP)
            .pushPoints([(LINK_L, 0)]).circle(LINK_LOAD_HOLE_D / 2).extrude(LINK_T))
    return link.cut(holes).cut(load)


def make_bicep():
    """Bicep plano: disco sobre la brida del hombro y placa sobre las orejas del codo."""
    r1, r2, L = FLANGE_D / 2, BENCH_PLATE_R, BICEP_L
    phi = math.acos((r1 - r2) / L)
    c, sn = math.cos(phi), math.sin(phi)
    z0 = Z_FLANGE_TOP
    body = (cq.Workplane("XY").workplane(offset=z0)
            .moveTo(r1 * c, r1 * sn)
            .threePointArc((-r1, 0), (r1 * c, -r1 * sn))
            .lineTo(L + r2 * c, -r2 * sn)
            .threePointArc((L + r2, 0), (L + r2 * c, r2 * sn))
            .close().extrude(BICEP_T))
    # nervios sobre los dos bordes rectos (direccion del borde: (sn, -c))
    edge_len = L * sn
    a, b = BICEP_RIB_INSET, edge_len - BICEP_RIB_INSET
    for sy in (1, -1):
        pts = []
        for d, inset in ((a, 0), (b, 0), (b, BICEP_RIB_T), (a, BICEP_RIB_T)):
            x = r1 * c + d * sn - inset * c
            y = r1 * sn - d * c - inset * sn
            pts.append((x, sy * y))
        rib = (cq.Workplane("XY").workplane(offset=z0 + BICEP_T)
               .polyline(pts).close().extrude(BICEP_RIB_H))
        body = body.union(rib)
    shoulder = (cq.Workplane("XY").workplane(offset=z0)
                .pushPoints(polar(LINK_BOLT_R, LINK_BOLT_N, 0.0)).circle(M4_CLEAR / 2).extrude(BICEP_T))
    elbow_pts = [(L + x, y) for x, y in polar(EAR_HOLE_R, 4, 0.0)]
    elbow = (cq.Workplane("XY").workplane(offset=z0)
             .pushPoints(elbow_pts).circle(M4_CLEAR / 2).extrude(BICEP_T))
    bore = (cq.Workplane("XY").workplane(offset=z0)
            .pushPoints([(L, 0)]).circle(BENCH_BORE_D / 2).extrude(BICEP_T))
    return body.cut(shoulder).cut(elbow).cut(bore)


def make_forearm():
    """Antebrazo: disco sobre la brida del codo, viga y placa de pinza en la punta."""
    r1, L, hw = FLANGE_D / 2, FOREARM_L, TOOL_PLATE_W / 2
    z0 = Z_FLANGE_TOP
    z1 = z0 + FOREARM_T
    ang = math.atan2(hw, L) + math.acos(r1 / math.hypot(L, hw))   # tangente desde la esquina
    tx, ty = r1 * math.cos(ang), r1 * math.sin(ang)
    body = (cq.Workplane("XY").workplane(offset=z0)
            .moveTo(tx, ty).threePointArc((-r1, 0), (tx, -ty))
            .lineTo(L, -hw).lineTo(L, hw).close().extrude(FOREARM_T))
    x_back = L - TOOL_PLATE_T
    plate = (cq.Workplane("XY").workplane(offset=z0)
             .moveTo(x_back, -hw).lineTo(L, -hw).lineTo(L, hw).lineTo(x_back, hw).close()
             .extrude(TOOL_PLATE_H))
    body = body.union(plate)
    # nervios laterales que terminan como cartelas de la placa de pinza
    z_top = z0 + TOOL_PLATE_H
    for y0 in (-hw, hw - FOREARM_RIB_T):
        rib = (cq.Workplane("XZ").workplane(offset=-y0 - FOREARM_RIB_T)
               .moveTo(FOREARM_RIB_X0, z1).lineTo(FOREARM_RIB_X0, z1 + FOREARM_RIB_H)
               .lineTo(x_back - FOREARM_GUSSET_L, z1 + FOREARM_RIB_H)
               .lineTo(x_back, z_top).lineTo(x_back, z1).close().extrude(FOREARM_RIB_T))
        body = body.union(rib)
    elbow = (cq.Workplane("XY").workplane(offset=z0)
             .pushPoints(polar(LINK_BOLT_R, LINK_BOLT_N, 0.0)).circle(M4_CLEAR / 2).extrude(FOREARM_T))
    # interfaz de herramienta, taladrada a lo largo de X sobre la placa de punta
    zc = z0 + TOOL_AXIS_DZ
    tool = cq.Workplane("YZ").workplane(offset=x_back).center(0, zc)
    bolts = polar(TOOL_BCD / 2, 4, 45.0)
    cuts = (tool.circle((TOOL_PILOT_D + FIT) / 2).extrude(TOOL_PLATE_T)
            .union(tool.pushPoints(bolts).circle(M5_CLEAR / 2).extrude(TOOL_PLATE_T))
            .union(tool.pushPoints([(0, TOOL_BCD / 2)]).circle(TOOL_DOWEL_D / 2).extrude(TOOL_PLATE_T))
            .union(tool.pushPoints(bolts).polygon(6, (M5_NUT_AF + 0.2) / math.cos(math.pi / 6))
                   .extrude(M5_NUT_H + 0.2)))
    # paso de cable al ras de la placa: el conector del servo (7.6 x 2.5) entra acostado
    slot = (cq.Workplane("XY").workplane(offset=z1)
            .moveTo(FOREARM_SLOT_X[0], -hw).lineTo(FOREARM_SLOT_X[1], -hw)
            .lineTo(FOREARM_SLOT_X[1], -hw + FOREARM_RIB_T).lineTo(FOREARM_SLOT_X[0], -hw + FOREARM_RIB_T)
            .close().extrude(FOREARM_SLOT_H))
    return body.cut(elbow).cut(cuts).cut(slot)


def check_forearm(parts, bicep_local):
    """Antebrazo sobre la brida del codo: contra el actuador y contra el bicep al plegar."""
    pose = parts["OutputFlange_V3A"][1]
    forearm = make_forearm().val()
    ok = True
    for n, (wp, loc, _) in parts.items():
        if n in ("Link_V3A", "BenchBracket_V3A"):
            continue
        v = forearm.moved(pose).intersect(wp.val().moved(loc)).Volume()
        if v > 1e-3:
            ok = False
            print(f"  INTERFERENCIA Antebrazo / {n}: {v:.3f} mm3")
    # bicep visto desde el codo; el antebrazo gira sobre el eje del codo
    dz = Z_FLANGE_TOP - (Z_STATOR_TOP + HOUSING_BASE_T)
    bicep = bicep_local.moved(cq.Location(cq.Vector(-BICEP_L, 0, -dz)))
    for deg in range(0, 360, 30):
        rot = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), deg)
        v = forearm.moved(rot).intersect(bicep).Volume()
        if v > 1e-3:
            ok = False
            print(f"  INTERFERENCIA Antebrazo / Bicep a {deg} grados: {v:.3f} mm3")
    print("  antebrazo sin interferencias (codo y bicep, giro completo)" if ok else "  REVISAR antebrazo")
    return forearm.moved(pose)


def check_bicep(parts, original_step):
    """Bicep contra el actuador del hombro y contra una copia en la posicion del codo."""
    pose = parts["OutputFlange_V3A"][1]
    bicep = make_bicep().val().moved(pose)
    # el codo queda desplazado: su cara de orejas (z=28) apoya en la cara trasera del bicep
    dz = Z_FLANGE_TOP - (Z_STATOR_TOP + HOUSING_BASE_T)
    to_elbow = pose * cq.Location(cq.Vector(BICEP_L, 0, dz))
    others = {}
    for n, (wp, loc, _) in parts.items():
        if n not in ("Link_V3A",):
            others["hombro/" + n] = wp.val().moved(loc)
        if n != "BenchBracket_V3A":
            others["codo/" + n] = wp.val().moved(to_elbow * loc)
    if original_step:
        kept = kept_solids(original_step)
        for i, s in enumerate(kept):
            others[f"hombro/original{i}"] = s
            others[f"codo/original{i}"] = s.moved(to_elbow)
    ok = True
    for n, shape in others.items():
        v = bicep.intersect(shape).Volume()
        if v > 1e-3:
            ok = False
            print(f"  INTERFERENCIA Bicep / {n}: {v:.3f} mm3")
    print("  bicep sin interferencias (hombro y codo)" if ok else "  REVISAR bicep")
    return bicep


def make_bench_bracket():
    """Soporte de banco en L: placa con el patron de orejas, pie y dos cartelas."""
    z0 = Z_STATOR_TOP + HOUSING_BASE_T          # cara de apoyo sobre las orejas
    z1 = z0 + BENCH_PLATE_T                     # frente de la placa
    w, h = BENCH_W / 2, BENCH_AXIS_H
    plate = (cq.Workplane("XY").workplane(offset=z0).circle(BENCH_PLATE_R).extrude(BENCH_PLATE_T)
             .union(cq.Workplane("XY").workplane(offset=z0)
                    .moveTo(-w, -h).lineTo(w, -h).lineTo(w, 0).lineTo(-w, 0).close()
                    .extrude(BENCH_PLATE_T)))
    foot = (cq.Workplane("XY").workplane(offset=z1 - BENCH_FOOT_L)
            .moveTo(-w, -h).lineTo(w, -h).lineTo(w, -h + BENCH_FOOT_T).lineTo(-w, -h + BENCH_FOOT_T)
            .close().extrude(BENCH_FOOT_L))
    body = plate.union(foot)
    # cartelas: triangulo en el plano YZ, detras de la placa
    for x0 in (-w, w - BENCH_GUSSET_T):
        g = (cq.Workplane("YZ").workplane(offset=x0)
             .moveTo(-h + BENCH_FOOT_T, z0).lineTo(0, z0)
             .lineTo(-h + BENCH_FOOT_T, z1 - BENCH_FOOT_L).close().extrude(BENCH_GUSSET_T))
        body = body.union(g)
    bore = cq.Workplane("XY").workplane(offset=z0).circle(BENCH_BORE_D / 2).extrude(BENCH_PLATE_T)
    ear_holes = (cq.Workplane("XY").workplane(offset=z0)
                 .pushPoints(polar(EAR_HOLE_R, 4, 0.0)).circle(M4_CLEAR / 2).extrude(BENCH_PLATE_T))
    bench_holes = (cq.Workplane("XZ").workplane(offset=h - BENCH_FOOT_T)
                   .pushPoints([(sx * BENCH_HOLE_X, z) for sx in (-1, 1) for z in BENCH_HOLE_Z])
                   .circle(BENCH_HOLE_D / 2).extrude(BENCH_FOOT_T))
    return body.cut(bore).cut(ear_holes).cut(bench_holes)


def make_motor_adapter():
    """Placa entre el motor NEMA 17 y la base del Stator."""
    z0 = Z_STATOR_BOT - MOTOR_PLATE_T
    ears = polar(EAR_HOLE_R, 4, 0.0)
    plate = (cq.Workplane("XY").workplane(offset=z0).circle(MOTOR_PLATE_R).extrude(MOTOR_PLATE_T)
             .union(cq.Workplane("XY").workplane(offset=z0).pushPoints(ears).circle(LUG_R)
                    .extrude(MOTOR_PLATE_T)))
    h = MOTOR_HOLE_SQ / 2
    cuts = (cq.Workplane("XY").workplane(offset=z0)
            .circle((MOTOR_PILOT_D + 2 * FIT) / 2).extrude(MOTOR_PLATE_T)
            .union(cq.Workplane("XY").workplane(offset=z0).pushPoints(ears)
                   .circle(M4_CLEAR / 2).extrude(MOTOR_PLATE_T)))
    plate = plate.cut(cuts)
    # avellanados desde la cara que apoya en el Stator: las cabezas quedan tapadas
    return (plate.faces(">Z").workplane(origin=(0, 0, Z_STATOR_BOT))
            .pushPoints([(h, h), (-h, h), (-h, -h), (h, -h)])
            .cskHole(M3_CLEAR, M3_CSK_D, 90))


def cam_flat():
    """Segmento que convierte el agujero redondo de la leva en agujero en D."""
    flat = SHAFT_ACROSS_FLAT - SHAFT_D / 2 + FIT / 2      # distancia del centro al plano
    r = CAM_BORE_D / 2 + 0.05                             # se solapa 0.05 con la pared
    h = CAM_Z_TOP - CAM_FLAT_Z0
    seg = (cq.Workplane("XY").workplane(offset=CAM_FLAT_Z0).circle(r).extrude(h)
           .intersect(cq.Workplane("XY").workplane(offset=CAM_FLAT_Z0)
                      .moveTo(flat, -r).lineTo(2 * r, -r).lineTo(2 * r, r).lineTo(flat, r).close()
                      .extrude(h)))
    return seg.val().moved(cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), CAM_FLAT_DEG))


def load_original(step):
    """Piezas conservadas del STEP original, con el disco superior ya alineado."""
    solids = cq.importers.importStep(str(step)).solids().vals()
    if len(solids) != ORIGINAL_SOLIDS:
        raise ValueError(f"se esperaban {ORIGINAL_SOLIDS} solidos, hay {len(solids)}")
    # centro del disco superior = centro del aro interior de su rodamiento
    ring = solids[ORIGINAL_GROUPS["Bearing26x10x8_U"][1]].BoundingBox()
    cx, cy = (ring.xmin + ring.xmax) / 2, (ring.ymin + ring.ymax) / 2
    back = cq.Location(cq.Vector(-cx, -cy, 0))
    fwd = cq.Location(cq.Vector(cx, cy, 0))
    spin = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), UPPER_DISC_ROT)
    groups = {}
    for name, idx in ORIGINAL_GROUPS.items():
        group = [solids[i] for i in idx]
        if name in UPPER_GROUPS:
            group = [g.moved(fwd * spin * back) for g in group]
        groups[name] = group
    # leva, collar y plano del agujero en D: una sola pieza impresa, un solo cuerpo
    cam = groups["ShaftCam"]
    fused = cam[0].fuse(cam_flat(), *cam[1:]).clean()
    if len(fused.Solids()) != 1:
        raise ValueError(f"la leva quedo en {len(fused.Solids())} cuerpos")
    groups["ShaftCam"] = fused.Solids()
    return groups


def kept_solids(step):
    return [s for group in load_original(step).values() for s in group]


def make_bearing(z):
    """Envolvente del 6806-2RS (pieza comprada; geometria interna no modelada)."""
    return (cq.Workplane("XY").workplane(offset=z)
            .circle(BRG_D / 2).circle(BRG_d / 2).extrude(BRG_B))


def build():
    pose = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), POSE_DEG)
    parts = {
        "OutputCarrier_V3A": (make_carrier(), pose, cq.Color(0.9, 0.5, 0.1)),
        "BearingHousing_V3A": (make_housing(), cq.Location(), cq.Color(0.6, 0.6, 0.65)),
        "BearingSpacer_V3A": (make_spacer(), pose, cq.Color(0.9, 0.9, 0.2)),
        "OutputFlange_V3A": (make_flange(), pose, cq.Color(0.2, 0.5, 0.9)),
        "Link_V3A": (make_link(), pose, cq.Color(0.2, 0.7, 0.3)),
        "BenchBracket_V3A": (make_bench_bracket(), cq.Location(), cq.Color(0.5, 0.35, 0.2)),
        "MotorAdapter_V3A": (make_motor_adapter(), cq.Location(), cq.Color(0.7, 0.3, 0.3)),
        "Bearing6806_2RS_A": (make_bearing(Z_BRG_A), cq.Location(), cq.Color(0.3, 0.3, 0.3)),
        "Bearing6806_2RS_B": (make_bearing(Z_BRG_B), cq.Location(), cq.Color(0.3, 0.3, 0.3)),
    }
    return parts


ACTUATOR_PARTS = ("OutputCarrier_V3A", "BearingHousing_V3A", "BearingSpacer_V3A", "OutputFlange_V3A",
                  "MotorAdapter_V3A", "Bearing6806_2RS_A", "Bearing6806_2RS_B")


def export_complete(parts, original_step, target):
    """Actuador completo armado: piezas originales conservadas + piezas nuevas."""
    groups = load_original(original_step)
    asm = cq.Assembly(name="ActuatorV3A_Completo")
    shapes = {}
    for name, group in groups.items():
        comp = cq.Compound.makeCompound(group)
        asm.add(comp, name=name, color=cq.Color(0.8, 0.8, 0.75))
        for i, g in enumerate(group):
            shapes[f"{name}[{i}]"] = g
    for name in ACTUATOR_PARTS:
        wp, loc, color = parts[name]
        asm.add(wp, name=name, loc=loc, color=color)
        shapes[name] = wp.val().moved(loc)
    # interferencia de todos contra todos (los cuerpos de una misma pieza original no se comparan)
    names = list(shapes)
    boxes = {n: shapes[n].BoundingBox() for n in names}
    ok = True
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("[")[0] == b.split("[")[0]:
                continue
            A, B = boxes[a], boxes[b]
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin):
                continue
            v = shapes[a].intersect(shapes[b]).Volume()
            if v > 1e-3:
                ok = False
                print(f"  INTERFERENCIA {a} / {b}: {v:.3f} mm3")
    print("  actuador completo sin interferencias" if ok else "  REVISAR actuador completo")
    asm.export(str(target))
    print("escrito:", target)
    cam_target = Path(target).with_name("ShaftCam_V3A.STEP")
    cq.exporters.export(cq.Compound.makeCompound(groups["ShaftCam"]), str(cam_target))
    print("escrito:", cam_target)


def check(parts, original_step):
    """Interferencias entre piezas nuevas y contra las piezas que se conservan."""
    placed = {n: wp.val().moved(loc) for n, (wp, loc, _) in parts.items()}
    names = list(placed)
    ok = True
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = placed[a].intersect(placed[b]).Volume()
            if v > 1e-3:
                ok = False
                print(f"  INTERFERENCIA {a} / {b}: {v:.3f} mm3")
    if original_step:
        kept = kept_solids(original_step)
        print(f"  piezas originales conservadas: {len(kept)} solidos")
        for n, shape in placed.items():
            v = sum(shape.intersect(k).Volume() for k in kept)
            if v > 1e-3:
                ok = False
                print(f"  INTERFERENCIA {n} / original: {v:.3f} mm3")
    print("  sin interferencias" if ok else "  REVISAR")
    return ok


if __name__ == "__main__":
    out_dir = R.LEGADO / "V3A_salida"
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = build()
    asm = cq.Assembly(name="ActuatorV3A_Salida")
    for name, (wp, loc, color) in parts.items():
        asm.add(wp, name=name, loc=loc, color=color)
        bb = wp.val().BoundingBox()
        print(f"{name:20s} vol={wp.val().Volume():9.1f} mm3  "
              f"D={max(bb.xlen, bb.ylen):6.2f}  z=[{bb.zmin:.2f}, {bb.zmax:.2f}]")
    check(parts, sys.argv[1] if len(sys.argv) > 1 else None)
    target = out_dir / "ActuatorV3A_Salida.STEP"
    asm.export(str(target))
    print("escrito:", target)
    for part, fname in (("Link_V3A", "Eslabon_V3A.STEP"), ("BenchBracket_V3A", "SoporteBanco_V3A.STEP")):
        wp, loc, _ = parts[part]
        cq.exporters.export(wp.val().moved(loc), str(out_dir / fname))
        print("escrito:", out_dir / fname)
    bicep = check_bicep(parts, sys.argv[1] if len(sys.argv) > 1 else None)
    bb = bicep.BoundingBox()
    print(f"Bicep_V3A            vol={bicep.Volume():9.1f} mm3  largo={BICEP_L + FLANGE_D / 2 + BENCH_PLATE_R:.1f}  "
          f"z=[{bb.zmin:.2f}, {bb.zmax:.2f}]")
    cq.exporters.export(bicep, str(out_dir / "Bicep_V3A.STEP"))
    print("escrito:", out_dir / "Bicep_V3A.STEP")
    # ActuatorV3A_Completo.STEP y las piezas sueltas salen de exportar_piezas_v3a.py
    forearm = check_forearm(parts, make_bicep().val())
    bb = forearm.BoundingBox()
    print(f"Antebrazo_V3A        vol={forearm.Volume():9.1f} mm3  largo={FOREARM_L + FLANGE_D / 2:.1f}  "
          f"z=[{bb.zmin:.2f}, {bb.zmax:.2f}]")
    cq.exporters.export(forearm, str(out_dir / "Antebrazo_V3A.STEP"))
    print("escrito:", out_dir / "Antebrazo_V3A.STEP")
