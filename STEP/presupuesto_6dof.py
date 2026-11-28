"""Presupuesto de masa y torque estático para el brazo de 6 DOF propuesto.

Cadena: J1 hombro pitch (fijo al banco), J2 hombro roll, J3 codo (30E),
J4 rotación del antebrazo, J5 muñeca pitch y J6 giro de la pinza (STS3215).
Es la cadena S-R-S de presupuesto_7dof.py sin el yaw del húmero, con los
actuadores 30E y los eslabones actuales de 200 mm.

Reusa las masas y el modelo de impresión de presupuesto_7dof.py.
Uso:  python presupuesto_6dof.py            (necesita CadQuery)
"""
import presupuesto_7dof as p

L_BRAZO = 0.20       # eje del hombro -> eje del codo (Bicep_V3A)
L_ANTEBRAZO = 0.20   # eje del codo -> centro de la muñeca
X_J2 = p.X_J2        # COM del actuador del roll, sobre el eje del brazo
X_J4 = p.X_J5        # servo de rotación del antebrazo, después del codo
M_NEMA17_60_EXTRA = p.MOTORES["NEMA17-60"][1] - p.MOTORES["NEMA17-40"][1]

ACTUADOR_30E = [
    ("Stator30E_V3A", 1), ("CycloidalGear30_V3A", 2), ("ShaftCam30_V3A", 1),
    ("OutputCarrier30E_V3A", 1), ("AnilloPines30E_V3A", 1), ("BearingHousing30E_V3A", 1),
    ("BearingSpacer_V3A", 1), ("OutputFlange30E_V3A", 1), ("MotorAdapter_V3A", 1),
    ("TapaMotor_V3A", 1), ("EngranajeSensor_V3A", 1), ("PortaIman_V3A", 1),
    ("SoporteSensor_V3A", 1), ("Motor_NEMA17_40", 1), ("Bearing6806_2RS", 2),
    ("Bearing26x10x8", 2), ("Bearing14x8x4", 1), ("Bearing684ZZ", 2),
    ("Pin_4x24_ISO8734", 37), ("Pin_4x16_ISO2338", 1), ("Screw_M4x25_ISO4762", 4),
    ("Screw_M4x50_ISO4762", 4), ("Nut_M4_ISO4032", 14), ("Screw_M3x8_ISO10642", 4),
    ("Screw_M3x10_ISO4762", 2), ("Nut_M3_ISO4032", 2),
]
p.M_CATALOGO.setdefault("Bearing684ZZ", 0.0015)   # catálogo, aprox. 1,5 g


def cadena(act30e, m_j2, pinza, bicep, antebrazo):
    xc, xw = L_BRAZO, L_BRAZO + L_ANTEBRAZO
    servo = p.M_STS + p.M_SOPORTE_STS
    return [  # (nombre, masa, x)
        ("Actuador J2 roll", m_j2, X_J2),
        ("Eslabón brazo", bicep * L_BRAZO / 0.20, xc / 2),      # Bicep_V3A mide 200 entre ejes
        ("Cables brazo", p.M_CABLE_M * L_BRAZO, xc / 2),
        ("Actuador J3 codo 30E", act30e, xc),
        ("Servo J4 + soporte", servo, xc + X_J4),
        ("Eslabón antebrazo", antebrazo * L_ANTEBRAZO / 0.20, (xc + xw) / 2),
        ("Cables antebrazo", p.M_CABLE_M * L_ANTEBRAZO, (xc + xw) / 2),
        ("Muñeca J5+J6", 2 * servo, xw + 0.02),
        ("Pinza", pinza, xw + p.D_PINZA + 0.05),
    ]


def main():
    act30e = p.suma(ACTUADOR_30E)
    _act, pinza, bicep, antebrazo = p.masas_base()
    xc, xw = L_BRAZO, L_BRAZO + L_ANTEBRAZO
    x_carga = xw + p.D_CARGA
    print(f"Actuador 30E completo (con tapa, motor 40 mm y encoder): {act30e*1000:.0f} g")
    print(f"Con NEMA 17 de 60 mm: {(act30e + M_NEMA17_60_EXTRA)*1000:.0f} g")

    for etiqueta, m_j2 in (("J2 = 30E con NEMA 17-40", act30e),
                           ("J2 = 30E con NEMA 17-60", act30e + M_NEMA17_60_EXTRA)):
        c = cadena(act30e, m_j2, pinza, bicep, antebrazo)
        print(f"\n== {etiqueta}: masa móvil {sum(m for _, m, _ in c)*1000:.0f} g (sin J1) ==")
        print(f"{'Articulación':18s}" + "".join(f"{f'carga {k*1000:.0f} g':>18s}" for k in p.CARGAS))
        filas = {n: [] for n in ("J1 hombro pitch", "J2 hombro roll", "J3 codo", "J4-J6 muñeca")}
        for carga in p.CARGAS:
            todo = [(m, x) for _, m, x in c] + [(carga, x_carga)]
            sin_j2 = [(m, x) for n, m, x in c if not n.startswith("Actuador J2")] + [(carga, x_carga)]
            pinza_y_carga = [(pinza, xw + p.D_PINZA + 0.05), (carga, x_carga)]
            filas["J1 hombro pitch"].append(p.torque(todo, 0.0))
            filas["J2 hombro roll"].append(p.torque(sin_j2, 0.0))
            filas["J3 codo"].append(p.torque(todo, xc))
            filas["J4-J6 muñeca"].append(p.torque(pinza_y_carga, xw))   # muñeca flexionada 90°
        for n, vals in filas.items():
            print(f"{n:18s}" + "".join(f"{e:8.2f} / {d:5.2f}  " for e, d in vals))

    print(f"\n(estático / con α = {p.ALFA:.2f} rad/s²; N·m; brazo extendido horizontal)")


if __name__ == "__main__":
    main()
