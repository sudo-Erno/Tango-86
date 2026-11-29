"""Brazo V3A completo: soporte de banco, hombro, bicep, codo, antebrazo y pinza.

Genera:
    STEP/brazo/Brazo_V3A.STEP      ensamblaje que referencia las piezas de piezas/
    STEP/brazo/BOM_Brazo_V3A.csv   lista de materiales completa
    STEP/piezas/                   se agregan SoporteBanco_V3A, Bicep_V3A y Antebrazo_V3A

Uso:
    python exportar_brazo_v3a.py            (lee ../fuente/ActuatorV3.STEP; otro STEP como argumento)

Las articulaciones se muestran giradas en multiplos de 60 grados: asi los 6 pines de
salida vuelven a caer en los agujeros de los discos sin recalcular el reductor.
La electronica no tiene modelo 3D; figura en el BOM como "sin modelo".
"""
import csv
import sys

import cadquery as cq

import actuator_v3a_salida as a
import exportar_piezas_v3a as e
import pinza_v3a as p
import accesorios_v3a as x
import rutas as R

SHOULDER_DEG = 60.0      # giro de la salida del hombro respecto de la pose del actuador
ELBOW_DEG = -60.0
EAR_BOLT_L = 50.0        # orejas con soporte de banco (6 mm) o bicep (8 mm)
LINK_BOLT_L = 16.0
COVER_DEG = {"Hombro": -90.0, "Codo": 180.0}   # hacia donde mira la abrazadera (salida del cable)

ROTATING_PARTS = ("OutputCarrier_V3A", "BearingSpacer_V3A", "OutputFlange_V3A", "Screw_M4x25_ISO4762")
EAR_NUTS = range(5, 9)   # Nut_M4_ISO4032-5..8 son las de las orejas; el resto gira con la salida

# Componentes sin modelo 3D: (pieza, descripcion, cantidad, norma)
NOT_MODELLED = [
    ("Driver_TMC2209", "Driver de motor paso a paso", 2, ""),
    ("Microcontrolador", "ESP32 o Raspberry Pi Pico", 1, ""),
    ("Fuente_motores", "Fuente de 12 a 24 V para los motores", 1, ""),
    ("Regulador_servo", "Regulador (BEC) de 5 a 6 V y 3 A para el servo", 1, ""),
    ("Tornillo_M6_banco", "Tornillo M6 con tuerca para fijar el soporte a la mesa", 4, "ISO 4762 / ISO 4032"),
]


def rot(deg):
    return e.at(0, 0, 0, deg)


def actuator(tag, frame, joint_deg, plate_t):
    """Instancias de un actuador en `frame`, con la salida girada y tornillos de oreja largos."""
    turn = rot(joint_deg)
    out = []
    for name, part, loc in ACTUATOR_INST:
        if part == "Screw_M4x40_ISO4762":
            part = "Screw_M4x50_ISO4762"
            name = name.replace("M4x40", "M4x50")
            loc = e.at(0, 0, plate_t) * loc
        moves = part in ROTATING_PARTS or (part == "Nut_M4_ISO4032" and int(name.rsplit("-", 1)[1]) not in EAR_NUTS)
        out.append((f"{tag}_{name}", part, frame * (turn * loc if moves else loc)))
    # motor, tapa y tornillo de la abrazadera (a lo largo de Y en el sistema de la tapa)
    cover = frame * rot(COVER_DEG[tag])
    side = x.COVER_SLIT_W / 2 + x.EAR_T
    along_y = cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90.0)
    out += [(f"{tag}_Motor_NEMA17_40-1", "Motor_NEMA17_40", frame),
            (f"{tag}_TapaMotor_V3A-1", "TapaMotor_V3A", cover),
            (f"{tag}_Screw_M3x20_ISO4762-1", "Screw_M3x20_ISO4762",
             cover * e.at(x.EAR_SCREW_X, side, x.EAR_SCREW_Z) * along_y),
            (f"{tag}_Nut_M3_ISO4032-1", "Nut_M3_ISO4032",
             cover * e.at(x.EAR_SCREW_X, -side - p.NUT["M3"][2], x.EAR_SCREW_Z) * along_y)]
    return out


def link_bolts(tag, frame, z_seat):
    return [(f"{tag}_Screw_M4x16_ISO4762-{i}", "Screw_M4x16_ISO4762", frame * e.at(x, y, z_seat))
            for i, (x, y) in enumerate(a.polar(a.LINK_BOLT_R, a.LINK_BOLT_N, 0.0), 1)]


def frames(pose):
    """Marcos del brazo: mundo, brida del hombro, actuador del codo, brida del codo y pinza."""
    world = cq.Location()
    out_s = rot(SHOULDER_DEG) * pose                              # brida del hombro
    dz = a.Z_FLANGE_TOP - (a.Z_STATOR_TOP + a.HOUSING_BASE_T)     # orejas del codo sobre el bicep
    elbow = out_s * e.at(a.BICEP_L, 0, dz)
    out_e = elbow * rot(ELBOW_DEG) * pose                         # brida del codo
    tool = out_e * cq.Location(cq.Plane(origin=(a.FOREARM_L, 0, a.Z_FLANGE_TOP + a.TOOL_AXIS_DZ),
                                        xDir=(0, 1, 0), normal=(1, 0, 0))) * e.at(p.PINION_X, 0, 0)
    return world, out_s, elbow, out_e, tool


def build(original_step):
    global ACTUATOR_INST
    act_parts, ACTUATOR_INST, _placed = e.build(original_step)
    grip_parts, fixed, moving, pinion = p.build()
    pose = a.build()["OutputFlange_V3A"][1]

    parts = {k: v for k, v in act_parts.items() if k != "Screw_M4x40_ISO4762"}
    parts.update({
        "Screw_M4x50_ISO4762": (e.socket_head_screw(EAR_BOLT_L), "Comprada", "Tornillo Allen cabeza cilindrica M4x50", "ISO 4762"),
        "Screw_M4x16_ISO4762": (e.socket_head_screw(LINK_BOLT_L), "Comprada", "Tornillo Allen cabeza cilindrica M4x16", "ISO 4762"),
        "SoporteBanco_V3A": (a.make_bench_bracket().val(), "Impresa", "Soporte de banco en L", ""),
        "Bicep_V3A": (a.make_bicep().val(), "Impresa", "Bicep, 200 mm entre ejes", ""),
        "Antebrazo_V3A": (a.make_forearm().val(), "Impresa", "Antebrazo con placa de pinza ISO 9409-1-31.5-4-M5", ""),
    })
    parts.update(grip_parts)
    wp = lambda w: w.val()
    parts.update({
        "Motor_NEMA17_40": (wp(x.make_motor()), "Comprada", "Motor paso a paso NEMA 17 de 40 mm, eje D5 con plano (envolvente nominal)", "NEMA ICS 16"),
        "TapaMotor_V3A": (wp(x.make_motor_cover()), "Impresa", "Tapa de motor con abrazadera (PETG)", ""),
        "CanalBicep_V3A": (wp(x.make_bicep_duct()), "Impresa", "Tapa del canal de cables del bicep", ""),
        "CanalAntebrazo_V3A": (wp(x.make_forearm_duct()), "Impresa", "Tapa del canal de cables del antebrazo", ""),
        "Screw_M3x20_ISO4762": (p.cap_screw("M3", x.EAR_SCREW_L), "Comprada", "Tornillo Allen cabeza cilindrica M3x20", "ISO 4762"),
    })

    world, out_s, elbow, out_e, tool = frames(pose)

    inst = [("SoporteBanco_V3A-1", "SoporteBanco_V3A", world)]
    inst += actuator("Hombro", world, SHOULDER_DEG, a.BENCH_PLATE_T)
    inst.append(("Bicep_V3A-1", "Bicep_V3A", out_s))
    inst.append(("CanalBicep_V3A-1", "CanalBicep_V3A", out_s * x.bicep_rib_frame()[0]))
    inst += link_bolts("Hombro", out_s, a.Z_FLANGE_TOP + a.BICEP_T)
    inst += actuator("Codo", elbow, ELBOW_DEG, a.BICEP_T)
    inst.append(("Antebrazo_V3A-1", "Antebrazo_V3A", out_e))
    inst.append(("CanalAntebrazo_V3A-1", "CanalAntebrazo_V3A", out_e * x.forearm_rib_frame()[0]))
    inst += link_bolts("Codo", out_e, a.Z_FLANGE_TOP + a.FOREARM_T)
    inst += [(f"Pinza_{n}", part, tool * loc) for n, part, loc in p.posed(fixed, moving, pinion, 0.0)]
    return parts, inst


def check(parts, inst):
    shapes = {n: parts[part][0].moved(loc) for n, part, loc in inst}
    names = list(shapes)
    boxes = {n: shapes[n].BoundingBox() for n in names}
    fastener = lambda n: any(t in n for t in ("Screw_", "Nut_", "Pin_"))
    clash, contacts = False, 0
    for i, s in enumerate(names):
        for t in names[i + 1:]:
            if fastener(s) and fastener(t):
                continue
            A, B = boxes[s], boxes[t]
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin):
                continue
            v = shapes[s].intersect(shapes[t]).Volume()
            if v > 0.05 and (fastener(s) or fastener(t)) and v < 0.6:
                contacts += 1        # agujero del mismo diametro nominal que el tornillo
            elif v > 0.05:
                clash = True
                print(f"  INTERFERENCIA {s} / {t}: {v:.3f} mm3")
    print(f"  contactos sin juego tornillo/agujero: {contacts}")
    print("  REVISAR interferencias" if clash else "  brazo sin interferencias")
    all_box = None
    for b in boxes.values():
        all_box = b if all_box is None else all_box.add(b)
    print(f"  envolvente: {all_box.xlen:.0f} x {all_box.ylen:.0f} x {all_box.zlen:.0f} mm")


def main(original_step):
    out_dir = R.BRAZO
    out_dir.mkdir(exist_ok=True)
    parts_dir = R.PIEZAS
    parts, inst = build(original_step)
    check(parts, inst)
    for name in ("SoporteBanco_V3A", "Bicep_V3A", "Antebrazo_V3A", "Motor_NEMA17_40", "TapaMotor_V3A",
                 "CanalBicep_V3A", "CanalAntebrazo_V3A", "Screw_M3x20_ISO4762"):
        e.write_step(parts_dir / f"{name}.STEP", {name: parts[name][0]})
    e.write_step(out_dir / "Brazo_V3A.STEP", {k: v[0] for k, v in parts.items()}, inst, "Brazo_V3A")
    qty = {}
    for _name, part, _loc in inst:
        qty[part] = qty.get(part, 0) + 1
    order = {"Impresa": 0, "Comprada": 1}
    rows = sorted(parts.items(), key=lambda kv: order[kv[1][1]])
    with open(out_dir / "BOM_Brazo_V3A.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Pieza", "Descripcion", "Cantidad", "Tipo", "Norma", "Archivo"])
        i = 0
        for i, (name, (_shape, tipo, desc, norma)) in enumerate(rows, 1):
            w.writerow([i, name, desc, qty[name], tipo, norma, f"piezas/{name}.STEP"])
        for j, (name, desc, n, norma) in enumerate(NOT_MODELLED, i + 1):
            w.writerow([j, name, desc, n, "Comprada (sin modelo)", norma, ""])
    print("escrito:", out_dir / "Brazo_V3A.STEP", f"({len(parts)} piezas, {len(inst)} instancias)")
    print("escrito:", out_dir / "BOM_Brazo_V3A.csv")


if __name__ == "__main__":
    main(R.original_step())
