"""Presupuesto de masa y torque estático para el brazo de 7 DOF (S-R-S).

Masas de piezas impresas: calculadas desde piezas/*.STEP con un modelo de
cáscara (perímetros macizos + relleno). Masas compradas: catálogo.
Torques: peor pose estática por articulación + término inercial con
aceleración angular ALFA. Todas las distancias en metros, masas en kg.

Uso:  python presupuesto_7dof.py            (necesita CadQuery)
"""
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
PIEZAS = os.path.join(HERE, "piezas")
G = 9.81

# --- Impresión -------------------------------------------------------------
DENSIDAD = {"PLA": 1.24, "PETG": 1.27}   # g/cm3
PARED = 0.12        # cm: 3 perímetros de 0,4 mm (y capas superior/inferior equivalentes)
RELLENO = 0.30      # fracción de relleno en el interior

MATERIAL = {"MotorAdapter_V3A": "PETG", "TapaMotor_V3A": "PETG"}

# --- Compradas (catálogo, kg) ---------------------------------------------
M_CATALOGO = {
    "Motor_NEMA17_40": 0.280,     # 17HS4401
    "Bearing6806_2RS": 0.019,
    "Bearing26x10x8": 0.019,      # 6000-2RS
    "Bearing14x8x4": 0.002,       # MR148
    "Servo_MG996R": 0.055,
}
ACERO = 7.85        # g/cm3 para tornillería (volumen del STEP)

# --- Geometría del brazo de 7 DOF (editar) --------------------------------
L_BRAZO = 0.28      # centro del hombro -> eje del codo
L_ANTEBRAZO = 0.24  # eje del codo -> centro de la muñeca
D_PINZA = 0.06      # centro de muñeca -> cara de la pinza (brackets de muñeca)
L_DEDOS = 0.1175    # cara de la pinza -> punta de los dedos (Pinza_V3A)
D_CARGA = D_PINZA + L_DEDOS - 0.02   # objeto agarrado a 20 mm de la punta

X_J2 = 0.03         # COM del actuador del roll del hombro, sobre el eje del brazo
X_J3 = 0.09         # COM del actuador del yaw del hombro (en línea con el húmero)
X_J5 = 0.05         # servo de rotación del antebrazo, después del codo

M_ACT_L = 0.90      # actuador "L" del hombro (supuesto: NEMA17-60 + cicloidal grande)
M_STS = 0.055       # servo Feetech STS3215
M_SOPORTE_STS = 0.030
M_CABLE_M = 0.040   # kg/m de mazo de cables (CAN + alimentación + bus servos)

ALFA = math.pi      # rad/s2 de aceleración para el término dinámico (180 °/s2)
CARGAS = (0.0, 0.25, 0.5)

# --- Capacidad de actuadores ----------------------------------------------
ETA = 0.70          # eficiencia supuesta del cicloidal impreso
F_DIN = 0.55        # fracción del par de retención usable en movimiento (stepper)
MOTORES = {          # par de retención N·m, masa kg
    "NEMA17-40": (0.40, 0.28),
    "NEMA17-48": (0.55, 0.36),
    "NEMA17-60": (0.65, 0.50),
    "NEMA23-56": (1.26, 0.70),
}
STS3215_CONT = {"7.4 V": 0.65, "12 V": 0.95}   # ~1/3 del par de bloqueo


def masa_impresa(nombre):
    s = cq.importers.importStep(os.path.join(PIEZAS, nombre + ".STEP"))
    v = sum(x.Volume() for x in s.solids().vals()) / 1000      # cm3
    a = sum(x.Area() for x in s.solids().vals()) / 100         # cm2
    cascara = min(v, a * PARED)
    rho = DENSIDAD[MATERIAL.get(nombre, "PLA")]
    return rho * (cascara + RELLENO * (v - cascara)) / 1000


def masa_acero(nombre):
    s = cq.importers.importStep(os.path.join(PIEZAS, nombre + ".STEP"))
    return ACERO * sum(x.Volume() for x in s.solids().vals()) / 1e6


def suma(items):
    total = 0.0
    for nombre, n in items:
        if nombre in M_CATALOGO:
            m = M_CATALOGO[nombre]
        elif nombre.startswith(("Screw_", "Nut_", "Pin_")):
            m = masa_acero(nombre)
        else:
            m = masa_impresa(nombre)
        total += m * n
    return total


def masas_base():
    act = suma([("Stator", 1), ("CycloidalGear", 2), ("ShaftCam_V3A", 1),
                ("OutputCarrier_V3A", 1), ("BearingHousing_V3A", 1),
                ("BearingSpacer_V3A", 1), ("OutputFlange_V3A", 1),
                ("MotorAdapter_V3A", 1), ("TapaMotor_V3A", 1),
                ("Motor_NEMA17_40", 1), ("Bearing6806_2RS", 2),
                ("Bearing26x10x8", 2), ("Bearing14x8x4", 1),
                ("Screw_M4x25_ISO4762", 4), ("Screw_M4x50_ISO4762", 4),
                ("Nut_M4_ISO4032", 14), ("Screw_M3x8_ISO10642", 4)])
    pinza = suma([("PinzaBase_V3A", 1), ("PinzaGuia_V3A", 1), ("PinzaRiel_V3A", 2),
                  ("PinzaCremallera_V3A", 2), ("PinzaDedoA_V3A", 1),
                  ("PinzaDedoB_V3A", 1), ("PinzaPinon_V3A", 1),
                  ("PinzaCentrador_V3A", 1), ("Servo_MG996R", 1),
                  ("Screw_M3x10_ISO4762", 4), ("Screw_M3x12_ISO4762", 1),
                  ("Screw_M3x16_ISO4762", 4), ("Screw_M3x35_ISO4762", 4),
                  ("Nut_M3_ISO4032", 12), ("Pin_5x10_ISO2338", 1)])
    bicep = suma([("Bicep_V3A", 1), ("CanalBicep_V3A", 1)])
    antebrazo = suma([("Antebrazo_V3A", 1), ("CanalAntebrazo_V3A", 1)])
    return act, pinza, bicep, antebrazo


def torque(masas, eje):
    """masas: [(m, x)] con x a lo largo del brazo. Devuelve estático y con ALFA."""
    est = sum(m * G * (x - eje) for m, x in masas if x > eje)
    inercia = sum(m * (x - eje) ** 2 for m, x in masas if x > eje)
    return est, est + inercia * ALFA


def main():
    act, pinza, bicep, antebrazo = masas_base()
    m_brazo = bicep * (L_BRAZO - X_J3) / 0.20          # eslabón escalado por largo
    m_antebrazo = antebrazo * L_ANTEBRAZO / 0.20
    m_muneca = 2 * (M_STS + M_SOPORTE_STS)

    print("== Masas calculadas (relleno %.0f %%, pared %.1f mm) ==" % (RELLENO * 100, PARED * 10))
    print(f"Actuador V3A completo (con tapa y motor) : {act*1000:6.0f} g")
    print(f"Pinza V3A con MG996R                     : {pinza*1000:6.0f} g")
    print(f"Bícep V3A (200 mm)                       : {bicep*1000:6.0f} g")
    print(f"Antebrazo V3A (200 mm)                   : {antebrazo*1000:6.0f} g")

    xc = L_BRAZO
    xw = L_BRAZO + L_ANTEBRAZO
    cadena = [  # (nombre, masa, x)
        ("Actuador J2 (L)", M_ACT_L, X_J2),
        ("Actuador J3 (L)", M_ACT_L, X_J3),
        ("Eslabón brazo", m_brazo, (X_J3 + xc) / 2),
        ("Cables brazo", M_CABLE_M * L_BRAZO, xc / 2),
        ("Actuador codo V3A", act, xc),
        ("Servo J5 + soporte", M_STS + M_SOPORTE_STS, xc + X_J5),
        ("Eslabón antebrazo", m_antebrazo, (xc + xw) / 2),
        ("Cables antebrazo", M_CABLE_M * L_ANTEBRAZO, (xc + xw) / 2),
        ("Muñeca J6+J7", m_muneca, xw + 0.02),
        ("Pinza", pinza, xw + D_PINZA + 0.05),
    ]
    total = sum(m for _, m, _ in cadena)
    print("\n== Cadena de 7 DOF, brazo extendido horizontal ==")
    print(f"{'Elemento':22s} {'masa g':>7s} {'x mm':>6s}")
    for n, m, x in cadena:
        print(f"{n:22s} {m*1000:7.0f} {x*1000:6.0f}")
    print(f"{'TOTAL móvil (sin J1)':22s} {total*1000:7.0f}")

    print(f"\n== Torque requerido [N·m]  (estático / con α = {ALFA:.2f} rad/s²) ==")
    filas = []
    for carga in CARGAS:
        masas = [(m, x) for _, m, x in cadena] + [(carga, xw + D_CARGA)]
        sin_j2 = [(m, x) for n, m, x in cadena if n != "Actuador J2 (L)"] + [(carga, xw + D_CARGA)]
        fin = [(m, x) for n, m, x in cadena if x >= xw] + [(carga, xw + D_CARGA)]
        fin_j7 = [(m, x) for n, m, x in cadena if n == "Pinza"] + [(carga, xw + D_CARGA)]
        j1 = torque(masas, 0.0)
        j2 = torque(sin_j2, 0.0)
        j4 = torque(masas, xc)
        j3 = j4    # yaw con codo a 90° y antebrazo horizontal: mismo brazo de palanca
        j6 = torque([(m, x) for m, x in fin if x > xw + 0.021], xw)
        j5 = torque(fin_j7, xw)   # muñeca flexionada 90°: la pinza cuelga de lado
        j7 = j5
        filas.append((carga, [j1, j2, j3, j4, j5, j6, j7]))

    nombres = ["J1 hombro pitch", "J2 hombro roll", "J3 hombro yaw", "J4 codo",
               "J5 antebrazo yaw", "J6 muñeca pitch", "J7 muñeca yaw"]
    print(f"{'Articulación':18s}" + "".join(f"{f'carga {c*1000:.0f} g':>18s}" for c in CARGAS))
    for i, n in enumerate(nombres):
        print(f"{n:18s}" + "".join(f"{f[1][i][0]:8.2f} / {f[1][i][1]:5.2f}  " for f in filas))

    print(f"\n== Capacidad estimada (η = {ETA}, fracción dinámica = {F_DIN}) ==")
    for nombre, (th, m) in MOTORES.items():
        for i in (19, 30, 40):
            print(f"{nombre:10s} {i:2d}:1  retención {th*i*ETA:5.1f} N·m   en movimiento {th*i*ETA*F_DIN:5.1f} N·m   motor {m*1000:.0f} g")
    for v, t in STS3215_CONT.items():
        print(f"STS3215 a {v}: continuo ≈ {t:.2f} N·m")


if __name__ == "__main__":
    main()
