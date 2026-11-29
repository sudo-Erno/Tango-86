"""Exporta el actuador V3A como piezas separadas y como ensamblaje con instancias.

Genera:
    STEP/piezas/<Pieza>.STEP           una pieza por archivo, en su sistema local
    STEP/brazo/ActuatorV3A_Completo.STEP   ensamblaje que referencia esas piezas (BOM con cantidades)
    STEP/brazo/BOM_ActuatorV3A.csv     lista de materiales

Uso:
    python exportar_piezas_v3a.py            (lee ../fuente/ActuatorV3.STEP; otro STEP como argumento)

La tornilleria se modela con sus medidas de norma pero sin rosca helicoidal.
"""
import csv
import math
import re
import sys
from pathlib import Path

import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_DocumentTool

import actuator_v3a_salida as a
import rutas as R

# --- Tornilleria (medidas de norma) ------------------------------------------
M4_D, M4_HEAD_D, M4_HEAD_H, M4_SOCKET, M4_SOCKET_DEPTH = 4.0, 7.0, 4.0, 3.0, 2.0   # ISO 4762
M4_NUT_AF, M4_NUT_H = 7.0, 3.2                                                     # ISO 4032
M3_D, M3_CSK_HEAD_D, M3_SOCKET, M3_SOCKET_DEPTH = 3.0, 6.0, 2.0, 1.1               # ISO 10642
HUB_BOLT_L = 25.0
EAR_BOLT_L = 40.0        # actuador solo; 45 con soporte de banco, 50 con bicep
MOTOR_SCREW_L = 8.0


def rot_z(deg, center=(0.0, 0.0)):
    cx, cy = center
    return cq.Location(cq.Vector(cx, cy, 0), cq.Vector(0, 0, 1), deg) if not (cx or cy) else (
        cq.Location(cq.Vector(cx, cy, 0)) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), deg)
        * cq.Location(cq.Vector(-cx, -cy, 0)))


def at(x, y, z, deg=0.0):
    return cq.Location(cq.Vector(x, y, z)) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), deg)


def hexagon(af):
    return af / math.cos(math.pi / 6)


def socket_head_screw(length):
    """ISO 4762 M4: asiento de la cabeza en z=0, vastago hacia -z."""
    s = (cq.Workplane("XY").circle(M4_HEAD_D / 2).extrude(M4_HEAD_H)
         .union(cq.Workplane("XY").circle(M4_D / 2).extrude(-length)))
    socket = (cq.Workplane("XY").workplane(offset=M4_HEAD_H - M4_SOCKET_DEPTH)
              .polygon(6, hexagon(M4_SOCKET)).extrude(M4_SOCKET_DEPTH))
    return s.cut(socket).val()


def hex_nut():
    """ISO 4032 M4: de z=0 a z=3.2, un vertice sobre +X."""
    return (cq.Workplane("XY").polygon(6, hexagon(M4_NUT_AF)).circle(M4_D / 2)
            .extrude(M4_NUT_H).val())


def countersunk_screw(length):
    """ISO 10642 M3: cara superior de la cabeza en z=0, largo total hacia -z."""
    k = (M3_CSK_HEAD_D - M3_D) / 2
    s = (cq.Workplane("XZ").moveTo(0, 0).lineTo(M3_CSK_HEAD_D / 2, 0).lineTo(M3_D / 2, -k)
         .lineTo(M3_D / 2, -length).lineTo(0, -length).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    socket = (cq.Workplane("XY").workplane(offset=-M3_SOCKET_DEPTH)
              .polygon(6, hexagon(M3_SOCKET)).extrude(M3_SOCKET_DEPTH))
    return s.cut(socket).val()


def original_placements(step):
    """Colocacion (local -> ensamblaje) de cada instancia del STEP original, por producto."""
    data = Path(step).read_text().split("DATA;", 1)[1]
    ents = {int(m.group(1)): " ".join(m.group(2).split())
            for m in re.finditer(r"#(\d+)\s*=\s*(.*?);\s*\n", data, re.S)}
    refs = lambda i: [int(x) for x in re.findall(r"#(\d+)", ents[i])]
    kind = lambda i: ents[i].split("(")[0].strip()
    vec = lambda i: cq.Vector(*[float(x) for x in
                                re.findall(r"-?\d+\.\d*(?:E[-+]?\d+)?", ents[i].split("'", 2)[2])[:3]])
    pd2name = {}
    for i in ents:
        if kind(i) == "PRODUCT_DEFINITION":
            pd2name[i] = re.findall(r"'([^']*)'", ents[refs(refs(i)[0])[0]])[0]
    rep2name = {}
    for i in ents:
        if kind(i) == "SHAPE_DEFINITION_REPRESENTATION":
            pds, rep = refs(i)
            pd = refs(pds)[0]
            if pd in pd2name:
                rep2name[rep] = pd2name[pd]
    out = {}
    for i, e in ents.items():
        if "REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION" not in e:
            continue
        r = refs(i)
        idt = [x for x in r if kind(x) == "ITEM_DEFINED_TRANSFORMATION"][0]
        child = [rep2name[x] for x in r if x in rep2name and rep2name[x] != "ActuatorV3"][0]
        ax = refs(idt)[0]
        o, z, x = (vec(v) for v in refs(ax))
        out.setdefault(child, []).append(cq.Plane(origin=o, xDir=x, normal=z).location)
    return out


def write_step(path, parts, instances=None, assembly_name=None):
    """Escribe piezas con nombre; con `instances`, un ensamblaje que las referencia."""
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    XCAFApp_Application.GetApplication_s().InitDocument(doc)
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    labels = {}
    for name, shape in parts.items():
        labels[name] = tool.AddShape(shape.wrapped, False)
        TDataStd_Name.Set_s(labels[name], TCollection_ExtendedString(name))
    if instances:
        top = tool.NewShape()
        TDataStd_Name.Set_s(top, TCollection_ExtendedString(assembly_name))
        for inst_name, part_name, loc in instances:
            comp = tool.AddComponent(top, labels[part_name], loc.wrapped)
            TDataStd_Name.Set_s(comp, TCollection_ExtendedString(inst_name))
        tool.UpdateAssemblies()
    writer = STEPCAFControl_Writer()
    writer.SetNameMode(True)
    writer.Transfer(doc, STEPControl_AsIs)
    writer.Write(str(path))


def build(original_step):
    """Piezas del actuador en su sistema local e instancias que lo arman."""
    placed = a.load_original(original_step)          # en coordenadas del ensamblaje, ya corregido
    place = original_placements(original_step)
    new = a.build()
    pose = new["OutputFlange_V3A"][1]
    ident = cq.Location()

    # centro del disco superior, para aplicarle el mismo giro que load_original
    ring = placed["Bearing26x10x8_U"][1].BoundingBox()
    up_center = ((ring.xmin + ring.xmax) / 2, (ring.ymin + ring.ymax) / 2)
    up_turn = rot_z(a.UPPER_DISC_ROT, up_center)

    def by_z(locs):   # las instancias del original, de abajo hacia arriba
        return sorted(locs, key=lambda l: l.toTuple()[0][2])

    gear_lo, gear_up = by_z(place["CycloidalGear"])
    b26_lo, b26_up = by_z(place["Bearing26x10x8"])
    b14_lo = by_z(place["Bearing14x8x4"])[0]
    cam_loc = place["ShaftCam"][0]
    gear_up, b26_up = up_turn * gear_up, up_turn * b26_up

    def local(group, loc):
        # La transformacion se aplica a la geometria de cada solido: una pieza con
        # ubicacion propia se exporta como referencia sin nombre.
        trsf = loc.inverse.wrapped.Transformation()
        baked = [cq.Shape.cast(BRepBuilderAPI_Transform(g.wrapped, trsf, True).Shape()) for g in group]
        return cq.Compound.makeCompound(baked)

    # nombre -> (forma local, tipo, descripcion, norma)
    parts = {
        "Stator": (local(placed["Stator"], ident), "Impresa", "Carcasa con 20 pines", ""),
        "CycloidalGear": (local(placed["CycloidalGear_L"], gear_lo), "Impresa", "Disco cicloidal, 19 lobulos", ""),
        "ShaftCam_V3A": (local(placed["ShaftCam"], cam_loc), "Impresa", "Leva con agujero en D", ""),
        "OutputCarrier_V3A": (new["OutputCarrier_V3A"][0].val(), "Impresa", "Porta-pines con cubo D29.9", ""),
        "BearingHousing_V3A": (new["BearingHousing_V3A"][0].val(), "Impresa", "Alojamiento de rodamientos de salida", ""),
        "BearingSpacer_V3A": (new["BearingSpacer_V3A"][0].val(), "Impresa", "Separador de aros interiores", ""),
        "OutputFlange_V3A": (new["OutputFlange_V3A"][0].val(), "Impresa", "Brida de salida D62", ""),
        "MotorAdapter_V3A": (new["MotorAdapter_V3A"][0].val(), "Impresa", "Adaptador NEMA 17 (PETG o ABS)", ""),
        "Bearing26x10x8": (local(placed["Bearing26x10x8_L"], b26_lo), "Comprada", "Rodamiento 6000-2RS 10x26x8", "ISO 15"),
        "Bearing14x8x4": (local(placed["Bearing14x8x4"], b14_lo), "Comprada", "Rodamiento MR148 8x14x4", "ISO 15"),
        "Bearing6806_2RS": (a.make_bearing(0).val(), "Comprada", "Rodamiento 6806-2RS 30x42x7 (envolvente)", "ISO 15"),
        "Screw_M4x25_ISO4762": (socket_head_screw(HUB_BOLT_L), "Comprada", "Tornillo Allen cabeza cilindrica M4x25", "ISO 4762"),
        "Screw_M4x40_ISO4762": (socket_head_screw(EAR_BOLT_L), "Comprada", "Tornillo Allen cabeza cilindrica M4x40", "ISO 4762"),
        "Nut_M4_ISO4032": (hex_nut(), "Comprada", "Tuerca hexagonal M4", "ISO 4032"),
        "Screw_M3x8_ISO10642": (countersunk_screw(MOTOR_SCREW_L), "Comprada", "Tornillo Allen cabeza avellanada M3x8", "ISO 10642"),
    }

    inst = [  # (instancia, pieza, colocacion)
        ("Stator-1", "Stator", ident),
        ("CycloidalGear-1", "CycloidalGear", gear_lo),
        ("CycloidalGear-2", "CycloidalGear", gear_up),
        ("ShaftCam_V3A-1", "ShaftCam_V3A", cam_loc),
        ("Bearing26x10x8-1", "Bearing26x10x8", b26_lo),
        ("Bearing26x10x8-2", "Bearing26x10x8", b26_up),
        ("Bearing14x8x4-1", "Bearing14x8x4", b14_lo),
        ("OutputCarrier_V3A-1", "OutputCarrier_V3A", pose),
        ("BearingHousing_V3A-1", "BearingHousing_V3A", ident),
        ("BearingSpacer_V3A-1", "BearingSpacer_V3A", pose),
        ("OutputFlange_V3A-1", "OutputFlange_V3A", pose),
        ("MotorAdapter_V3A-1", "MotorAdapter_V3A", ident),
        ("Bearing6806_2RS-1", "Bearing6806_2RS", at(0, 0, a.Z_BRG_A)),
        ("Bearing6806_2RS-2", "Bearing6806_2RS", at(0, 0, a.Z_BRG_B)),
    ]
    n = 0
    hub = a.polar(a.HUB_BOLT_R, a.HUB_BOLT_N, 45.0)
    z_seat = a.Z_FLANGE_TOP - a.FLANGE_CBORE_DEPTH
    z_nut = a.Z_PLATE_BOT + a.NUT_POCKET_DEPTH - M4_NUT_H
    for i, (x, y) in enumerate(hub, 1):
        inst.append((f"Screw_M4x25_ISO4762-{i}", "Screw_M4x25_ISO4762", pose * at(x, y, z_seat)))
        n += 1
        inst.append((f"Nut_M4_ISO4032-{n}", "Nut_M4_ISO4032", pose * at(x, y, z_nut)))
    z_lug = a.Z_STATOR_TOP + a.HOUSING_BASE_T
    z_under = a.Z_STATOR_BOT - a.MOTOR_PLATE_T - M4_NUT_H
    for i, (x, y) in enumerate(a.polar(a.EAR_HOLE_R, 4, 0.0), 1):
        inst.append((f"Screw_M4x40_ISO4762-{i}", "Screw_M4x40_ISO4762", at(x, y, z_lug)))
        n += 1
        inst.append((f"Nut_M4_ISO4032-{n}", "Nut_M4_ISO4032", at(x, y, z_under)))
    z_cap = a.Z_FLANGE_BOT + a.NUT_POCKET_DEPTH - M4_NUT_H
    for x, y in a.polar(a.LINK_BOLT_R, a.LINK_BOLT_N, 0.0):
        n += 1
        inst.append((f"Nut_M4_ISO4032-{n}", "Nut_M4_ISO4032", pose * at(x, y, z_cap)))
    h = a.MOTOR_HOLE_SQ / 2
    for i, (x, y) in enumerate([(h, h), (-h, h), (-h, -h), (h, -h)], 1):
        inst.append((f"Screw_M3x8_ISO10642-{i}", "Screw_M3x8_ISO10642", at(x, y, a.Z_STATOR_BOT)))
    return parts, inst, placed


def main(original_step):
    out_dir = R.BRAZO
    out_dir.mkdir(exist_ok=True)
    parts_dir = R.PIEZAS
    parts_dir.mkdir(exist_ok=True)
    parts, inst, placed = build(original_step)

    # 1) las instancias de piezas originales deben caer donde estaban los solidos
    expected = {"CycloidalGear-1": "CycloidalGear_L", "CycloidalGear-2": "CycloidalGear_U",
                "Bearing26x10x8-1": "Bearing26x10x8_L", "Bearing26x10x8-2": "Bearing26x10x8_U",
                "Bearing14x8x4-1": "Bearing14x8x4", "ShaftCam_V3A-1": "ShaftCam", "Stator-1": "Stator"}
    shapes = {name: parts[part][0].moved(loc) for name, part, loc in inst}
    ok = True
    for name, group in expected.items():
        # solido por solido: la booleana entre compuestos falla con cuerpos tangentes
        mine = shapes[name].Solids()
        for ref in placed[group]:
            c = ref.Center()
            near = [m for m in mine if (m.Center() - c).Length < 0.01]
            common = max((m.intersect(ref).Volume() for m in near), default=0.0)
            if abs(common - ref.Volume()) > 1e-3 * ref.Volume():
                ok = False
                print(f"  NO COINCIDE {name}: comun {common:.1f} de {ref.Volume():.1f} mm3")
    print("  instancias originales en su lugar" if ok else "  REVISAR colocacion")

    # 2) interferencias de todos contra todos (tornillo/tuerca: rosca no modelada)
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
                # agujero del mismo diametro nominal que el tornillo (orejas del Stator, D4.0)
                print(f"  contacto sin juego {p} / {q}: {v:.3f} mm3")
            elif v > 0.05:
                clash = True
                print(f"  INTERFERENCIA {p} / {q}: {v:.3f} mm3")
    print("  REVISAR interferencias" if clash else "  ensamblaje sin interferencias")

    for name, (shape, *_rest) in parts.items():
        write_step(parts_dir / f"{name}.STEP", {name: shape})
    write_step(out_dir / "ActuatorV3A_Completo.STEP", {k: v[0] for k, v in parts.items()},
               inst, "ActuatorV3A_Completo")
    qty = {}
    for _name, part, _loc in inst:
        qty[part] = qty.get(part, 0) + 1
    with open(out_dir / "BOM_ActuatorV3A.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Pieza", "Descripcion", "Cantidad", "Tipo", "Norma", "Archivo"])
        for i, (name, (_shape, tipo, desc, norma)) in enumerate(parts.items(), 1):
            w.writerow([i, name, desc, qty[name], tipo, norma, f"piezas/{name}.STEP"])
    print(f"escrito: {len(parts)} piezas en {parts_dir}")
    print("escrito:", out_dir / "ActuatorV3A_Completo.STEP", f"({len(inst)} instancias)")
    print("escrito:", out_dir / "BOM_ActuatorV3A.csv")


if __name__ == "__main__":
    main(R.original_step())
