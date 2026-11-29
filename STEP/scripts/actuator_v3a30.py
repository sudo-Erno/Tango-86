"""ActuatorV3A30 - reductor cicloidal 30:1, reemplazo directo del 19:1.

Cambia solo el nucleo del reductor; el resto del V3A queda igual:
    Stator30_V3A          carcasa con 31 ranuras para pines de acero (31 pines)
    CycloidalGear30_V3A   disco de 30 lobulos (x2: el superior va dado vuelta)
    ShaftCam30_V3A        leva con excentricidad 0.65 y agujero en D
    Pin_4x24_ISO8734      pines del anillo, acero templado (x31)
Se conservan OutputCarrier_V3A, BearingHousing_V3A, BearingSpacer_V3A,
OutputFlange_V3A, MotorAdapter_V3A, rodamientos y tornilleria.

Reduccion: 31 pines fijos y 30 lobulos -> salida = -entrada / 30.

Genera (version anterior, queda como referencia):
    STEP/piezas/<Pieza>.STEP            solo las cuatro piezas nuevas
    STEP/legado/30/
        ActuatorV3A30_Completo.STEP     ensamblaje con instancias
        BOM_ActuatorV3A30.csv
        ensamblaje_sw/colocaciones_v3a30.csv   para ArmarActuador_V3A30.bas
        piezas/                         copia de las piezas que usa

Uso:
    python actuator_v3a30.py            (lee ../fuente/ActuatorV3.STEP; otro STEP como argumento)

Verifica: leva reconstruida contra la original (con e=1), perfil sin
socavado, holgura disco-pines en una vuelta completa del disco, e
interferencias 3D del ensamblaje en varias posiciones de la leva.
Requiere CadQuery y numpy. Unidades: mm.
"""
import csv
import math
import sys

import cadquery as cq
import numpy as np

import actuator_v3a_salida as a
import exportar_piezas_v3a as e
import rutas as R
from exportar_ensamblaje_sw import array_data

# --- Reductor ---------------------------------------------------------------
N_PINS = 31
N_LOBES = N_PINS - 1          # 30 -> reduccion 30:1
PIN_CIRCLE_R = 28.0           # igual que el 19:1: el disco cabe en la misma carcasa
ECC = 0.65                    # K1 = ECC * N_PINS / PIN_CIRCLE_R = 0.72
PROFILE_GAP = 0.20            # holgura equidistante del perfil (el 19:1 tiene 0.21 a 0.48)
RING_PIN_D = 4.0              # ISO 8734 4 m6 x 24, acero templado
RING_PIN_L = 24.0
PIN_PHASE_DEG = None          # angulo del primer pin; None = el que permite usar un solo disco

# --- Carcasa: ranuras para los pines ---------------------------------------
GROOVE_D = RING_PIN_D + a.FIT          # el pin gira libre en la ranura (mismo criterio que los asientos)
STATOR_BORE_R = 27.3                   # boca de la ranura 3.8 < 4: el pin no cae hacia adentro
GROOVE_Z0 = -1.0                       # 1 mm dentro de la base; arriba lo retiene el alojamiento
STATOR_RING_R = 31.70                  # relleno hasta la pared original (31.65), con solape

# --- Disco ------------------------------------------------------------------
DISC_T = 8.0
DISC_Z = (2.0, 12.0)                   # caras inferiores de los discos (como el 19:1)
DISC_BORE_D = 26.1                     # 6000-2RS, D = 26, mas FIT
DISC_BORE_CHAMFER = 1.0
OUT_HOLE_D = a.PIN_D + 2 * ECC + a.FIT  # pines de salida D4 del porta-pines
LIGHT_HOLE_D = 4.0                     # alivianamientos del 19:1, intercalados
HOLE_START_DEG = a.POSE_DEG + 30.0     # pines del porta-pines a 52.181 + 60k
PROFILE_PTS_PER_LOBE = 40

# --- Leva (medidas de ShaftCam_V3A, salvo la excentricidad) -----------------
CAM_Z = -3.0                           # origen de la leva en el ensamblaje
CAM_LOWER_DEG = 90.0                   # excentrica inferior hacia +Y en la pose de referencia
CAM_SHAFT_R = 4.0                      # asiento del MR148 (d = 8)
CAM_ECC_R = 5.0                        # asiento del 6000 (d = 10)
CAM_COLLAR_R = 6.5
CAM_BORE_R = a.CAM_BORE_D / 2
CAM_FLAT_X = a.SHAFT_ACROSS_FLAT - a.SHAFT_D / 2 + a.FIT / 2   # 2.05
CAM_H = 23.0
CAM_FLAT_Z0 = a.CAM_FLAT_Z0 - CAM_Z    # 7 en coordenadas de la leva

# --- Cargas (para el informe) ------------------------------------------------
T_OUT = (2.0, 4.6, 8.4)                # N.m: prueba, NEMA17-40 en movimiento, retencion a 30:1
DISC_SHARE = 0.55                      # cada disco toma algo mas de la mitad (tolerancias)
E_PLA, NU_PLA = 3.5e3, 0.36            # MPa
E_STEEL, NU_STEEL = 210e3, 0.30


def rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], axis=-1)


def pin_centers(phase):
    k = np.arange(N_PINS)
    ang = np.radians(phase + k * 360.0 / N_PINS)
    return PIN_CIRCLE_R * np.stack([np.cos(ang), np.sin(ang)], axis=-1)


def disc_state(theta_deg, upper):
    """Centro y giro (grados) de un disco cuando la leva esta a theta_deg."""
    ecc = theta_deg + (180.0 if upper else 0.0)
    c = ECC * np.array([math.cos(math.radians(ecc)), math.sin(math.radians(ecc))])
    return c, -(theta_deg - CAM_LOWER_DEG) / N_LOBES


def pin_locus(phase, upper, n):
    """Trayectoria del centro de un pin vista desde el disco (curva teorica)."""
    p0 = pin_centers(phase)[0]
    pts = []
    for th in CAM_LOWER_DEG + np.linspace(0.0, 360.0 * N_LOBES, n, endpoint=False):
        c, r = disc_state(th, upper)
        pts.append(rot(p0 - c, -r))
    return np.array(pts)


def offset_inward(pts, d):
    t = np.roll(pts, -1, axis=0) - np.roll(pts, 1, axis=0)
    nrm = np.stack([t[:, 1], -t[:, 0]], axis=-1)
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    sign = -np.sign(np.sum(nrm * pts, axis=1))[:, None]    # hacia el centro
    return pts + sign * nrm * d


def resample(pts, n):
    seg = np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    closed = np.vstack([pts, pts[:1]])
    u = np.linspace(0.0, s[-1], n, endpoint=False)
    return np.stack([np.interp(u, s, closed[:, 0]), np.interp(u, s, closed[:, 1])], axis=-1)


def disc_profile(phase, upper=False, n=None):
    n = n or N_LOBES * PROFILE_PTS_PER_LOBE
    locus = pin_locus(phase, upper, 20 * n)
    return locus, resample(offset_inward(locus, RING_PIN_D / 2 + PROFILE_GAP), n)


def radial_signature(pts, m=3600):
    ang = np.arctan2(pts[:, 1], pts[:, 0])
    r = np.hypot(pts[:, 0], pts[:, 1])
    order = np.argsort(ang)
    grid = np.linspace(-math.pi, math.pi, m, endpoint=False)
    return np.interp(grid, ang[order], r[order], period=2 * math.pi)


def flip_mismatch(phase):
    """Diferencia entre el disco superior y el inferior dado vuelta (mm)."""
    _, lo = disc_profile(phase, False, 1200)
    _, up = disc_profile(phase, True, 1200)
    flipped = rot(lo * np.array([1.0, -1.0]), 2 * HOLE_START_DEG)
    return np.max(np.abs(radial_signature(flipped) - radial_signature(up)))


def find_pin_phase():
    pitch = 360.0 / N_PINS
    grid = np.linspace(0.0, pitch, 63, endpoint=False)
    best = min(grid, key=flip_mismatch)
    lo, hi = best - pitch / 62, best + pitch / 62
    for _ in range(40):                                      # seccion aurea
        m1, m2 = lo + 0.382 * (hi - lo), lo + 0.618 * (hi - lo)
        if flip_mismatch(m1) < flip_mismatch(m2):
            hi = m2
        else:
            lo = m1
    return (lo + hi) / 2


# --- Piezas -----------------------------------------------------------------
def make_disc(profile):
    """Disco en su sistema local: centro en el origen, caras en z=0 y z=DISC_T."""
    pts = [tuple(p) for p in profile]
    disc = cq.Workplane("XY").spline(pts, periodic=True).close().extrude(DISC_T)
    r, c = DISC_BORE_D / 2, DISC_BORE_CHAMFER
    bore = (cq.Workplane("XZ").moveTo(0, -0.01).lineTo(r + c + 0.01, -0.01).lineTo(r, c)
            .lineTo(r, DISC_T - c).lineTo(r + c + 0.01, DISC_T + 0.01).lineTo(0, DISC_T + 0.01)
            .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    holes = (cq.Workplane("XY").pushPoints(a.polar(a.PIN_R, a.PIN_N, HOLE_START_DEG))
             .circle(OUT_HOLE_D / 2).extrude(DISC_T)
             .union(cq.Workplane("XY").pushPoints(a.polar(a.PIN_R, a.PIN_N, HOLE_START_DEG + 30.0))
                    .circle(LIGHT_HOLE_D / 2).extrude(DISC_T)))
    return disc.cut(bore).cut(holes).val()


def make_cam(ecc):
    """Leva en su sistema local (como ShaftCam_V3A): excentrica inferior hacia +X."""
    def ring(r, z0, z1, x=0.0):
        return cq.Workplane("XY").workplane(offset=z0).center(x, 0).circle(r).extrude(z1 - z0)

    def cone(r0, r1, z0, z1, x=0.0):
        return (cq.Workplane("XZ").moveTo(0, z0).lineTo(r0, z0).lineTo(r1, z1).lineTo(0, z1).close()
                .revolve(360, (0, 0, 0), (0, 1, 0)).translate((x, 0, 0)))

    body = (cone(3.25, CAM_SHAFT_R, 0.0, 0.75)
            .union(ring(CAM_SHAFT_R, 0.75, 5.75))
            .union(cone(4.25, CAM_ECC_R, 5.0, 5.75, ecc))
            .union(ring(CAM_ECC_R, 5.75, 14.0, ecc))
            .union(ring(CAM_COLLAR_R, 13.5, 14.5))
            .union(ring(CAM_ECC_R, 14.0, 22.25, -ecc))
            .union(cone(CAM_ECC_R, 4.25, 22.25, CAM_H, -ecc)))
    bore = ring(CAM_BORE_R, 0.0, CAM_H)
    flat = (cq.Workplane("XY").workplane(offset=CAM_FLAT_Z0)
            .moveTo(CAM_FLAT_X, -CAM_BORE_R - 0.05).lineTo(CAM_BORE_R + 0.05, -CAM_BORE_R - 0.05)
            .lineTo(CAM_BORE_R + 0.05, CAM_BORE_R + 0.05).lineTo(CAM_FLAT_X, CAM_BORE_R + 0.05).close()
            .extrude(CAM_H - CAM_FLAT_Z0)
            .intersect(ring(CAM_BORE_R + 0.05, CAM_FLAT_Z0, CAM_H)))
    return body.cut(bore).union(flat).val().clean()


def make_stator(original_stator, phase):
    """Carcasa original sin sus 20 pines, con pared interior nueva y 31 ranuras."""
    solids = sorted(original_stator.Solids(), key=lambda s: -s.Volume())
    body, base = solids[0], next(s for s in solids if s.BoundingBox().zmax <= 0.01)
    shell = cq.Workplane("XY").add(body).union(cq.Workplane("XY").add(base))
    fill = (cq.Workplane("XY").circle(STATOR_RING_R).circle(STATOR_BORE_R)
            .extrude(a.Z_STATOR_TOP))
    grooves = (cq.Workplane("XY").workplane(offset=GROOVE_Z0)
               .pushPoints([tuple(p) for p in pin_centers(phase)])
               .circle(GROOVE_D / 2).extrude(a.Z_STATOR_TOP - GROOVE_Z0))
    out = shell.union(fill).cut(grooves).val().clean()
    if len(out.Solids()) != 1:
        raise ValueError(f"la carcasa quedo en {len(out.Solids())} cuerpos")
    return out


def make_ring_pin():
    """ISO 8734 4 m6 x 24 (chaflanes de punta no modelados, como la tornilleria)."""
    return cq.Workplane("XY").circle(RING_PIN_D / 2).extrude(RING_PIN_L).val()


# --- Verificaciones -----------------------------------------------------------
def check_cam(original_cam):
    # La original tiene dos huecos internos con forma de lente dentro del collar
    # (z 13.5 a 14.5, 2 x 9.9 mm3, restos del croquis); la reconstruida es maciza ahi.
    rebuilt = make_cam(1.0)
    outside = (cq.Workplane("XY").box(20, 20, 13.5, centered=(True, True, False))
               .union(cq.Workplane("XY").workplane(offset=14.5).box(20, 20, 10, centered=(True, True, False)))
               .val())
    diff = sum(x.intersect(outside).Volume() for x in (rebuilt.cut(original_cam), original_cam.cut(rebuilt)))
    collar = rebuilt.cut(original_cam).Volume() - rebuilt.cut(original_cam).intersect(outside).Volume()
    print(f"  leva reconstruida con e=1 contra ShaftCam_V3A: diferencia {diff:.3f} mm3"
          f" fuera del collar ({collar:.1f} mm3 rellenos dentro)")
    if diff > 0.5:
        raise ValueError("la reconstruccion de la leva no coincide con la original")


def check_profile(locus, profile):
    """El perfil debe quedar a RING_PIN_D/2 + PROFILE_GAP de toda la curva teorica."""
    d = RING_PIN_D / 2 + PROFILE_GAP
    worst = np.inf
    for chunk in np.array_split(profile, 20):
        dist = np.sqrt(((chunk[:, None, :] - locus[None, ::4, :]) ** 2).sum(-1)).min(1)
        worst = min(worst, dist.min())
    print(f"  perfil: radio {np.hypot(*profile.T).min():.3f} a {np.hypot(*profile.T).max():.3f},"
          f" distancia minima a la curva teorica {worst:.3f} (debe ser {d:.3f})")
    if worst < d - 0.01:
        raise ValueError("perfil socavado: bajar ECC o el diametro del pin")


def check_mesh(profile, phase):
    """Holgura disco-pines y disco-pines de salida durante una vuelta del disco."""
    pins = pin_centers(phase)
    flipped = rot(profile * np.array([1.0, -1.0]), 2 * HOLE_START_DEG)
    worst = {False: (np.inf, -np.inf), True: (np.inf, -np.inf)}
    for th in CAM_LOWER_DEG + np.linspace(0.0, 360.0 * N_LOBES, 1201):
        for upper, shape in ((False, profile), (True, flipped)):
            c, r = disc_state(th, upper)
            world = rot(shape, r) + c
            gap = np.sqrt(((world[:, None, :] - pins[None, :, :]) ** 2).sum(-1)).min(0) - RING_PIN_D / 2
            lo, hi = worst[upper]
            worst[upper] = (min(lo, gap.min()), max(hi, gap.min()))
    for upper, (lo, hi) in worst.items():
        print(f"  disco {'superior' if upper else 'inferior'}: holgura minima a los pines"
              f" {lo:.3f} a {hi:.3f} mm durante una vuelta completa")
        if lo < PROFILE_GAP - 0.02:
            raise ValueError("el disco toca los pines")
    out_gap = (OUT_HOLE_D - a.PIN_D) / 2 - ECC
    print(f"  pines de salida: holgura radial constante {out_gap:.3f} mm")


def report_loads(profile, phase):
    """Fuerzas por Blanche y Yang (1989), contacto de Hertz y flexion de los pines de salida."""
    k1 = ECC * N_PINS / PIN_CIRCLE_R
    print(f"\n  K1 = {k1:.3f}   reduccion {N_LOBES}:1")
    e_star = 1.0 / ((1 - NU_PLA ** 2) / E_PLA + (1 - NU_STEEL ** 2) / E_STEEL)
    # curvatura del perfil en el punto de contacto de cada pin, con la leva a 90 grados
    pins = pin_centers(phase)
    c, _ = disc_state(CAM_LOWER_DEG, False)
    world = profile + c
    nxt, prv = np.roll(world, -1, 0), np.roll(world, 1, 0)
    d1, d2 = (nxt - prv) / 2, nxt - 2 * world + prv
    kappa = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.linalg.norm(d1, axis=1) ** 3
    ecc_dir = math.radians(CAM_LOWER_DEG)
    for t in T_OUT:
        mc = DISC_SHARE * t * 1000                                   # N.mm por disco
        f_max = 4 * mc / (k1 * N_LOBES * PIN_CIRCLE_R)
        p_max = 0.0
        for p in pins:
            phi = (math.atan2(p[1], p[0]) - ecc_dir) % (2 * math.pi)
            s = math.sqrt(1 + k1 ** 2 - 2 * k1 * math.cos(phi))
            f = f_max * math.sin(phi) / s
            if f <= 0:
                continue
            i = np.argmin(np.hypot(*(world - p).T))
            inv_r = 2.0 / RING_PIN_D + kappa[i]                      # perfil convexo suma
            p_max = max(p_max, math.sqrt(f * e_star * inv_r / (math.pi * DISC_T)))
        f_out = 4 * mc / (a.PIN_N * a.PIN_R)
        lever = a.Z_PLATE_BOT - (DISC_Z[0] + DISC_T / 2)             # disco inferior
        sigma = 32 * f_out * lever / (math.pi * a.PIN_D ** 3)
        print(f"  T salida {t:4.1f} N.m: pin del anillo {f_max:5.1f} N, Hertz acero-PLA {p_max:5.1f} MPa;"
              f" pin de salida {f_out:5.1f} N, flexion {sigma:6.1f} MPa")


# --- Ensamblaje ---------------------------------------------------------------
def build(original_step, phase):
    parts, inst, placed = e.build(original_step)
    original_cam = parts["ShaftCam_V3A"][0]
    check_cam(original_cam.Solids()[0])

    locus, profile = disc_profile(phase)
    check_profile(locus, profile)
    check_mesh(profile, phase)

    stator = make_stator(parts["Stator"][0], phase)
    for old in ("Stator", "CycloidalGear", "ShaftCam_V3A"):
        del parts[old]
    new = {
        "Stator30_V3A": (stator, "Impresa", "Carcasa con 31 ranuras para pines de acero", ""),
        "CycloidalGear30_V3A": (make_disc(profile), "Impresa", "Disco cicloidal, 30 lobulos", ""),
        "ShaftCam30_V3A": (make_cam(ECC), "Impresa", f"Leva con excentricidad {ECC} y agujero en D", ""),
        "Pin_4x24_ISO8734": (make_ring_pin(), "Comprada", "Pasador cilindrico templado 4 m6 x 24", "ISO 8734"),
    }
    parts = {**new, **parts}

    c_lo, _ = disc_state(CAM_LOWER_DEG, False)
    c_up, _ = disc_state(CAM_LOWER_DEG, True)
    flip = (cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 2 * HOLE_START_DEG)
            * cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180.0))
    disc_lo = e.at(c_lo[0], c_lo[1], DISC_Z[0])
    disc_up = e.at(c_up[0], c_up[1], DISC_Z[1] + DISC_T) * flip
    moved = {
        "Stator-1": ("Stator30_V3A-1", "Stator30_V3A", cq.Location()),
        "CycloidalGear-1": ("CycloidalGear30_V3A-1", "CycloidalGear30_V3A", disc_lo),
        "CycloidalGear-2": ("CycloidalGear30_V3A-2", "CycloidalGear30_V3A", disc_up),
        "ShaftCam_V3A-1": ("ShaftCam30_V3A-1", "ShaftCam30_V3A", e.at(0, 0, CAM_Z, CAM_LOWER_DEG)),
        "Bearing26x10x8-1": ("Bearing26x10x8-1", "Bearing26x10x8", e.at(c_lo[0], c_lo[1], DISC_Z[0])),
        "Bearing26x10x8-2": ("Bearing26x10x8-2", "Bearing26x10x8", e.at(c_up[0], c_up[1], DISC_Z[1])),
    }
    out = []
    for name, part, loc in inst:
        out.append(moved.get(name, (name, part, loc)))
    for i, (x, y) in enumerate(pin_centers(phase), 1):
        out.append((f"Pin_4x24_ISO8734-{i}", "Pin_4x24_ISO8734", e.at(x, y, GROOVE_Z0)))
    return parts, out, profile


def check_assembly(parts, inst, label):
    shapes = {name: parts[part][0].moved(loc) for name, part, loc in inst}
    names = list(shapes)
    boxes = {k: shapes[k].BoundingBox() for k in names}
    fastener = lambda k: k.startswith(("Screw_", "Nut_"))
    clash = False
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            if fastener(p) and fastener(q):
                continue
            A, B = boxes[p], boxes[q]
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin):
                continue
            v = shapes[p].intersect(shapes[q]).Volume()
            if v > 0.05 and (fastener(p) or fastener(q)) and v < 0.5:
                continue        # tornillo en agujero de su mismo diametro nominal (rosca no modelada)
            if v > 0.05:
                clash = True
                print(f"  INTERFERENCIA {p} / {q}: {v:.3f} mm3")
    print(f"  {label}: " + ("REVISAR interferencias" if clash else "sin interferencias"))
    return not clash


def at_cam_angle(inst, theta):
    """Instancias del reductor con la leva girada a theta (el resto queda fijo)."""
    out = []
    spin = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), theta - CAM_LOWER_DEG)
    for name, part, loc in inst:
        if part == "ShaftCam30_V3A":
            loc = spin * loc
        elif part in ("CycloidalGear30_V3A", "Bearing26x10x8"):
            upper = name.endswith("-2")
            c0, r0 = disc_state(CAM_LOWER_DEG, upper)
            c1, r1 = disc_state(theta, upper)
            loc = (e.at(c1[0], c1[1], 0) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), r1 - r0)
                   * e.at(-c0[0], -c0[1], 0) * loc)
        elif part in ("OutputCarrier_V3A",):
            _, r1 = disc_state(theta, False)
            loc = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), r1) * loc
        out.append((name, part, loc))
    return out


def main(original_step):
    out_dir = R.LEGADO / "30"
    out_dir.mkdir(parents=True, exist_ok=True)
    phase = PIN_PHASE_DEG if PIN_PHASE_DEG is not None else find_pin_phase()
    print(f"  primer pin del anillo a {phase:.4f} grados;"
          f" disco superior = inferior dado vuelta (diferencia {flip_mismatch(phase):.4f} mm)")
    parts, inst, profile = build(original_step, phase)
    report_loads(profile, phase)

    print()
    ok = check_assembly(parts, inst, "ensamblaje en pose de referencia")
    reducer = [i for i in inst if i[1] in ("Stator30_V3A", "Pin_4x24_ISO8734", "CycloidalGear30_V3A",
                                           "ShaftCam30_V3A", "Bearing26x10x8", "Bearing14x8x4",
                                           "OutputCarrier_V3A")]
    for theta in (CAM_LOWER_DEG + 37.0, CAM_LOWER_DEG + 151.0, CAM_LOWER_DEG + 263.0):
        ok &= check_assembly(parts, at_cam_angle(reducer, theta), f"reductor con la leva a {theta:.0f} grados")
    if not ok:
        raise SystemExit("hay interferencias: no se escriben archivos")

    parts_dir = R.PIEZAS
    for name in ("Stator30_V3A", "CycloidalGear30_V3A", "ShaftCam30_V3A", "Pin_4x24_ISO8734"):
        e.write_step(parts_dir / f"{name}.STEP", {name: parts[name][0]})
    missing = [p for p in parts if not (parts_dir / f"{p}.STEP").exists()]
    if missing:
        raise SystemExit(f"faltan piezas/*.STEP de {missing}: correr exportar_piezas_v3a.py primero")
    e.write_step(out_dir / "ActuatorV3A30_Completo.STEP", {k: v[0] for k, v in parts.items()},
                 inst, "ActuatorV3A30_Completo")

    qty = {}
    for _name, part, _loc in inst:
        qty[part] = qty.get(part, 0) + 1
    with open(out_dir / "BOM_ActuatorV3A30.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Pieza", "Descripcion", "Cantidad", "Tipo", "Norma", "Archivo"])
        for i, (name, (_shape, tipo, desc, norma)) in enumerate(parts.items(), 1):
            w.writerow([i, name, desc, qty[name], tipo, norma, f"piezas/{name}.STEP"])

    sw_dir = out_dir / "ensamblaje_sw"
    sw_dir.mkdir(exist_ok=True)
    with open(sw_dir / "colocaciones_v3a30.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ensamblaje", "Instancia", "Componente", "Tipo"]
                   + [f"r{i}" for i in range(9)] + ["tx_mm", "ty_mm", "tz_mm"])
        for name, part, loc in inst:
            w.writerow(["ActuadorV3A30", name, part, "pieza"] + [f"{x:.12g}" for x in array_data(loc)])

    print("\nescrito: 4 piezas nuevas en", parts_dir)
    print("escrito:", out_dir / "ActuatorV3A30_Completo.STEP", f"({len(inst)} instancias)")
    print("escrito:", out_dir / "BOM_ActuatorV3A30.csv")
    print("escrito:", sw_dir / "colocaciones_v3a30.csv")
    R.empaquetar(out_dir, parts)


if __name__ == "__main__":
    main(R.original_step())
