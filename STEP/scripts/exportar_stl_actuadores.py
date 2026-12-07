"""Exporta las piezas imprimibles vigentes, sin regenerar ni modificar los STEP.

Desde cualquier directorio:
    uv run --with cadquery --with trimesh STEP/scripts/exportar_stl_actuadores.py
    ... exportar_stl_actuadores.py --dfm   # añade revisión FDM con cad instalado

STL binarios en mm, un archivo por diseño (las cantidades están en cada CSV).
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

import cadquery as cq
import trimesh
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

ROOT = Path(__file__).resolve().parents[2]
BUILD_VOLUME = (220.0, 220.0, 250.0)
TOLERANCE = 0.01  # mm absoluta; relativa en el spline periódico del disco
ANGLE = 0.03      # radianes (1.72 grados)
FLIP = {"OutputFlange_V3A", "OutputFlange30M_V3A", "CentradorChip_V3A",
        "PortaImanMotor_V3A"}
PETG = {"MotorAdapter_V3A", "TapaMotor_V3A", "TapaMotorEncoder_V3A", "PortaImanMotor_V3A"}


def orientation(name):
    if name.startswith("OutputFlange"):
        return "Cara ancha sobre la cama; resalte hacia arriba"
    if name == "CentradorChip_V3A":
        return "Brida sobre la cama; ventana hacia arriba"
    if name == "PortaImanMotor_V3A":
        return "Boca del eje sobre la cama; bolsillo del imán hacia arriba"
    if name in {"TapaMotor_V3A", "TapaMotorEncoder_V3A"}:
        return "Fondo sobre la cama; abertura hacia arriba"
    if name == "OutputCarrier30E_V3A":
        return "Plato sobre la cama; cubo hacia arriba"
    return "Base sobre la cama; eje Z vertical"


def mesh_signature(source, name):
    data = source.read_bytes().split(b"DATA;", 1)[1]
    settings = f"v1:{TOLERANCE}:{ANGLE}:{name in FLIP}".encode()
    if name == "CycloidalGear30_V3A":
        settings += b":relative"
    return (b"humanoid-stl " + hashlib.sha256(data + settings).hexdigest().encode()).ljust(80, b" ")


def export_piece(source, destination, name):
    shape = cq.importers.importStep(str(source)).val()
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError(f"{source}: se esperaba un sólido válido")
    # Integrar por tramos del spline: Volume() de CadQuery puede variar varios
    # puntos porcentuales con la tolerancia en el disco cicloidal periódico.
    properties = GProp_GProps()
    integration_error = BRepGProp.VolumePropertiesGK_s(
        shape.wrapped, properties, 1e-8, True, True)
    original_volume = properties.Mass()
    if integration_error < 0 or integration_error > 1e-5 or original_volume <= 0:
        raise ValueError(f"{source}: no se pudo integrar el volumen con precisión")
    if name in FLIP:
        shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    bounds = shape.BoundingBox()
    shape = shape.translate((-(bounds.xmin + bounds.xmax) / 2,
                             -(bounds.ymin + bounds.ymax) / 2, -bounds.zmin))
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Identificar fuente y ajustes en la cabecera binaria permite reanudar una
    # exportación. Se vuelven a verificar todas las propiedades de la malla.
    signature = mesh_signature(source, name)
    previous_signature = b""
    if destination.exists():
        with destination.open("rb") as stream:
            previous_signature = stream.read(80)
    if previous_signature != signature:
        # exporters.export no reenvía la opción relative al escritor STL.
        if not shape.exportStl(str(destination), tolerance=TOLERANCE,
                               angularTolerance=ANGLE, ascii=False,
                               relative=name == "CycloidalGear30_V3A"):
            raise ValueError(f"{destination}: falló la escritura STL")
        with destination.open("r+b") as stream:
            stream.write(signature)
    mesh = trimesh.load_mesh(destination, process=True)
    # OCCT puede añadir triángulos de área cero en aristas de caras tangentes.
    # Quitarlos no rellena huecos ni cambia la geometría o el volumen.
    nondegenerate = mesh.nondegenerate_faces()
    removed = int(len(mesh.faces) - nondegenerate.sum())
    if removed:
        mesh.update_faces(nondegenerate)
        mesh.remove_unreferenced_vertices()
        mesh.export(destination, file_type="stl")
        with destination.open("r+b") as stream:
            stream.write(signature)
    extent = mesh.extents
    if not (mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume):
        raise ValueError(f"{destination}: malla abierta, normales incoherentes o volumen inválido")
    if len(mesh.split(only_watertight=False)) != 1:
        raise ValueError(f"{destination}: malla desconectada")
    if any(size > limit for size, limit in zip(extent, BUILD_VOLUME)):
        raise ValueError(f"{destination}: no entra en {BUILD_VOLUME}")
    if abs(mesh.bounds[0, 2]) > 0.001:
        raise ValueError(f"{destination}: no apoya en Z=0")
    volume_error = abs(mesh.volume - original_volume) / original_volume
    if volume_error > 0.005:
        raise ValueError(f"{destination}: error de volumen {volume_error:.2%}")
    return {"dimensiones_mm": [round(float(v), 3) for v in extent],
            "triangulos": len(mesh.faces), "triangulos_degenerados_eliminados": removed,
            "malla_cerrada": True,
            "normales_coherentes": True, "cuerpos": 1,
            "volumen_step_mm3": round(original_volume, 3),
            "tolerancia_lineal_relativa": name == "CycloidalGear30_V3A",
            "error_volumen_relativo": round(float(volume_error), 7),
            "entra_en_220x220x250": True}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=ROOT / "STL")
    parser.add_argument("--dfm", action="store_true", help="revisar cada malla única con cad stl dfm")
    args = parser.parse_args()
    output = args.salida.resolve()
    if args.dfm and not shutil.which("cad"):
        parser.error("--dfm requiere cad en PATH")
    cache, report, dfm_summary = {}, {}, []

    def convert(source, destination, name):
        content = source.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        # Las copias por actuador difieren en el HEADER (ruta/fecha), pero
        # comparten exactamente las entidades geométricas de DATA.
        geometry_digest = hashlib.sha256(content.split(b"DATA;", 1)[1]).hexdigest()
        key = (geometry_digest, name in FLIP)
        if key in cache:
            previous, stats = cache[key]
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(previous, destination)
        else:
            stats = export_piece(source, destination, name)
            cache[key] = destination, stats
            if args.dfm:
                material = "petg" if name in PETG else "pla"
                command = ["cad", "stl", "dfm", str(destination), "--technology", "fdm",
                           "--material", material, "--build-volume", "220x220x250",
                           "--nozzle", "0.4", "--layer-height", "0.2", "--json"]
                print(f"  Revisión FDM: {name}", flush=True)
                result = subprocess.run(command, capture_output=True, text=True)
                folder = output / "verificacion_fdm"
                folder.mkdir(parents=True, exist_ok=True)
                try:
                    findings = json.loads(result.stdout)
                except json.JSONDecodeError:
                    findings = {"stdout": result.stdout, "stderr": result.stderr}
                (folder / f"{name}.json").write_text(
                    json.dumps({"comando": command, "codigo_salida": result.returncode,
                                "resultado": findings}, ensure_ascii=False, indent=2) + "\n")
                dfm_summary.append({"pieza": name, "codigo_salida": result.returncode})
        relative = str(destination.relative_to(output))
        report[relative] = {"fuente": str(source.relative_to(ROOT)),
                            "sha256_step": digest,
                            "sha256_stl": hashlib.sha256(destination.read_bytes()).hexdigest(),
                            **stats}
        print(f"{relative}: {stats['dimensiones_mm']} mm", flush=True)
        return stats

    for joint in ("Hombro", "Codo"):
        for variant in ("ConEncoder", "SinEncoder"):
            source_folder = ROOT / "STEP" / "actuadores" / joint / variant
            folder = output / "actuadores" / joint / variant
            manifest = []
            with (source_folder / "BOM.csv").open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            for row in rows:
                if not row["Tipo"].startswith("Impresa"):
                    continue
                name = row["Pieza"]
                destination = folder / f"{name}.stl"
                stats = convert(source_folder / row["Archivo"], destination, name)
                manifest.append({"Archivo": destination.name, "Cantidad": row["Cantidad"],
                                 "Tipo": row["Tipo"], "Descripcion": row["Descripcion"],
                                 "Material_sugerido": "PETG" if name in PETG else "PLA (prototipo)",
                                 "Orientacion_exportada": orientation(name),
                                 "Dimensiones_XYZ_mm": " x ".join(map(str, stats["dimensiones_mm"]))})
            write_csv(folder / "LISTA_IMPRESION.csv", manifest)

    for name in ("ProbetaAsientos42_V3A", "ProbetaAjustes_V3A"):
        convert(ROOT / "STEP" / "piezas" / f"{name}.STEP", output / "probetas" / f"{name}.stl", name)

    (output / "verificacion_mallas.json").write_text(
        json.dumps({"unidades": "mm", "volumen_impresion_mm": BUILD_VOLUME,
                    "tolerancia_lineal_configurada": TOLERANCE,
                    "modo_tolerancia": "absoluta en mm; relativa en CycloidalGear30_V3A",
                    "tolerancia_angular_grados": math.degrees(ANGLE),
                    "archivos": report, "resumen_fdm": dfm_summary}, ensure_ascii=False, indent=2) + "\n")
    print(f"Exportados y verificados {len(report)} STL ({len(cache)} geometrías únicas) en {output}")


if __name__ == "__main__":
    main()
