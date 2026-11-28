"""Tornillos del brazo que no forman parte del actuador solo.

Uso: python exportar_tornillos_brazo.py
Escribe en piezas/ los M4 de oreja largos (soporte de banco y bicep) y el M4x16 de brida.
"""
from pathlib import Path

import actuator_v3a_salida as a
import exportar_piezas_v3a as e

OUT = Path(__file__).parent / "piezas"
LENGTHS = (16, 45, 50)   # brida-eslabon, orejas + soporte de banco, orejas + bicep


def main():
    grip = a.Z_STATOR_TOP + a.HOUSING_BASE_T - (a.Z_STATOR_BOT - a.MOTOR_PLATE_T)
    print(f"apilado de orejas (adaptador + stator + carcasa): {grip:.1f} mm")
    for extra, name in ((0.0, "actuador solo"), (a.BENCH_PLATE_T, "con soporte de banco"), (a.BICEP_T, "con bicep")):
        print(f"  {name}: agarre {grip + extra:.1f} + tuerca {e.M4_NUT_H:.1f} = {grip + extra + e.M4_NUT_H:.1f} mm")
    for length in LENGTHS:
        name = f"Screw_M4x{length}_ISO4762"
        e.write_step(OUT / f"{name}.STEP", {name: e.socket_head_screw(float(length))})
        print("escrito:", OUT / f"{name}.STEP")


if __name__ == "__main__":
    main()
