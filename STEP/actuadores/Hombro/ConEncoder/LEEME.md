# ActuadorHombro30M_V3A

Actuador 30:1 del hombro, sobre el soporte de banco (placa de 6 mm).

Con encoder: MT6701 en la cola del motor (motor de doble eje) y sensor Hall de cero en la salida.

Diseño, armado y verificaciones: [guia-v3a30m.md](../../../../docs/guia-v3a30m.md). Generado por `STEP/scripts/actuator_v3a30m.py`; no editar a mano.

## Contenido

- `ActuadorHombro30M_V3A.STEP`: actuador armado (un archivo, para ver sin SolidWorks)
- `piezas/`: un STEP por pieza (para imprimir o para la macro)
- `BOM.csv`: lista de materiales
- `ArmarActuador.bas` + `ensamblaje_sw/colocaciones.csv`: macro de SolidWorks que arma `ensamblaje_sw/ActuadorHombro30M_V3A.SLDASM`

## Imprimir

| Pieza | Cant. | Descripción |
|---|---:|---|
| `AnilloPines30E_V3A` | 1 | Anillo inferior de los pines de salida (agujeros D3.8: taladrar a 4.0) |
| `BearingHousing30M_V3A` | 1 | Alojamiento de rodamientos con bolsillo del Hall de cero |
| `BearingSpacer_V3A` | 1 | Separador de aros interiores |
| `CycloidalGear30_V3A` | 2 | Disco cicloidal, 30 lobulos |
| `MotorAdapter_V3A` | 1 | Adaptador NEMA 17 (PETG o ABS) |
| `OutputCarrier30E_V3A` | 1 | Porta-pines D51 para 6 pines de acero (agujeros D3.8: taladrar a 4.0) |
| `OutputFlange30M_V3A` | 1 | Brida de salida D62 con iman del cero |
| `PortaImanMotor_V3A` | 1 | Buje del iman sobre el eje trasero (PETG) |
| `ShaftCam30_V3A` | 1 | Leva con excentricidad 0.65 y agujero en D |
| `Stator30E_V3A` | 1 | Carcasa 30:1 con ranura para el anillo de pines |
| `TapaMotorEncoder_V3A` | 1 | Tapa de motor con alojamiento de la placa MT6701 (PETG) |

## Herramientas (imprimir una vez)

| Pieza | Cant. | Descripción |
|---|---:|---|
| `GalgaIman_V3A` | 1 | Galga para pegar el iman del motor |
| `CentradorChip_V3A` | 1 | Centrador del chip de la placa |

## Comprar

| Pieza | Cant. | Descripción |
|---|---:|---|
| `Bearing14x8x4` | 1 | Rodamiento MR148 8x14x4 |
| `Bearing26x10x8` | 2 | Rodamiento 6000-2RS 10x26x8 |
| `Bearing6806_2RS` | 2 | Rodamiento 6806-2RS 30x42x7 (envolvente) |
| `Hall_A3144_UA` | 1 | Sensor Hall unipolar A3144 (UA) o equivalente |
| `Iman_D3x2_axial` | 1 | Iman de neodimio D3 x 2 magnetizado axialmente (cero) |
| `Iman_D8x2_5` | 1 | Iman de neodimio D8 x 2.5 magnetizado diametralmente |
| `Motor_NEMA17_40D` | 1 | Motor paso a paso NEMA 17 de 40 mm, doble eje D5 (envolvente nominal) |
| `Nut_M3_ISO4032` | 1 | Tuerca hexagonal M3 |
| `Nut_M4_ISO4032` | 14 | Tuerca hexagonal M4 |
| `Pin_4x24_ISO8734` | 37 | Pasador cilindrico templado 4 m6 x 24 (anillo y salida) |
| `Screw_M3x20_ISO4762` | 1 | Tornillo Allen cabeza cilindrica M3x20 |
| `Screw_M3x8_ISO10642` | 4 | Tornillo Allen cabeza avellanada M3x8 |
| `Screw_M4x25_ISO4762` | 4 | Tornillo Allen cabeza cilindrica M4x25 |
| `Screw_M4x50_ISO4762` | 4 | Tornillo Allen cabeza cilindrica M4x50 |
| `Sensor_MT6701` | 1 | Placa MT6701 de hasta 24 x 24 mm |

## SolidWorks

1. Herramientas > Macro > Nueva y guardala como `ArmarActuador.swp` en esta carpeta.
2. En el editor VBA: Archivo > Importar archivo > `ArmarActuador.bas`. Borrá el módulo vacío y ejecutá `main`.
3. La macro crea los SLDPRT en `ensamblaje_sw/piezas/` y el SLDASM en `ensamblaje_sw/`.
