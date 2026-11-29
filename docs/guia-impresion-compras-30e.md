# Actuadores 30E: qué imprimir y qué comprar

> **Reemplazado por el 30M.** El encoder lateral del 30E se cambió por uno en la cola del motor ([guia-v3a30m.md](guia-v3a30m.md)). Las listas actualizadas de qué imprimir y comprar están en el `LEEME.md` de cada carpeta de `STEP/actuadores/` (hombro y codo, con y sin encoder). Esta guía queda como referencia del 30E; las probetas, la configuración de impresión y la tornillería del reductor siguen valiendo.

Lista completa para armar los **dos actuadores V3A 30:1 con encoder**: `ActuadorHombro30E_V3A` (hombro, sobre el soporte de banco) y `ActuadorCodo30E_V3A` (codo, sobre el bícep). Las dos versiones usan **las mismas piezas**, así que todo se imprime y se compra por duplicado. El diseño, las verificaciones y las cargas están en [guia-v3a30e.md](guia-v3a30e.md).

**Estado:** las piezas no tienen interferencias en el modelo, pero todavía no se imprimieron ni se ensayaron. Tratá los ajustes como punto de partida y empezá por las probetas.

## 1. Antes de imprimir: probetas de ajuste

Cada impresora deja los agujeros más chicos y los ejes más grandes en distinta medida. Antes de gastar filamento en el actuador, imprimí las dos probetas con el **mismo material y la misma configuración** que vas a usar en las piezas:

| Archivo (`STEP/piezas/`) | Tamaño | Qué te dice |
|---|---|---|
| `ProbetaAsientos42_V3A.STEP` | 100 × 116 × 7 mm | Qué asiento sostiene bien el 6806 (Ø42,0 a 42,3) |
| `ProbetaAjustes_V3A.STEP` | 158 × 140 × 7 mm | Asientos del 6000, MR148 y 684; cubos para el aro interior del 6806 y del MR148; agujeros piloto para los pasadores |

Cómo leerlas y qué parámetro cambiar: [guia-v3a30e.md, sección Impresión](guia-v3a30e.md#antes-de-imprimir-el-actuador-probetas-de-ajuste). Si todo calza con +0,1 mm (el valor del modelo), seguí. Si no, ajustá `FIT` y regenerá los STEP antes de imprimir.

## 2. Piezas a imprimir

Los archivos están en `STEP/piezas/`. Las cantidades son **por actuador**; para los dos, el doble.

| Pieza | Por actuador | Total (2) | Material | Orientación en la cama | Después de imprimir |
|---|---:|---:|---|---|---|
| `Stator30E_V3A` | 1 | 2 | PLA | Base sobre la cama | Probá un pasador en las ranuras Ø4,1: tiene que deslizar con la mano. Si traba, repasá con broca de 4 mm |
| `CycloidalGear30_V3A` | 2 | 4 | PLA (PA o PA-CF si vas a cargar mucho; ver nota) | Plano | Imprimí los cuatro iguales y marcá una cara de cada uno con fibra |
| `ShaftCam30_V3A` | 1 | 2 | PLA | Vertical | Probá el eje del motor: el plano tiene que calzar en la D |
| `OutputCarrier30E_V3A` | 1 | 2 | PLA | Plato sobre la cama, cubo hacia arriba | **Taladrá a 4,0 mm** los 6 agujeros de los pines (salen a Ø3,8) |
| `AnilloPines30E_V3A` | 1 | 2 | PLA | Plano | **Taladrá a 4,0 mm** los 6 agujeros |
| `BearingSpacer_V3A` | 1 | 2 | PLA | Plano | — |
| `BearingHousing30E_V3A` | 1 | 2 | PLA | Base sobre la cama | **Lleva soportes** bajo el brazo del sensor, el buje de los 684 y la lengüeta. Limpiá bien los asientos Ø9,1 |
| `OutputFlange30E_V3A` | 1 | 2 | PLA | Cara de los dientes sobre la cama | Revisá que los dientes no tengan pata de elefante: si la tienen, limala o activá la compensación del laminador |
| `MotorAdapter_V3A` | 1 | 2 | **PETG o ABS** | Plano | Va pegado al motor, que calienta; en PLA se puede ablandar |
| `EngranajeSensor_V3A` | 1 | 2 | PLA | Cara superior sobre la cama, cuello hacia arriba | **Taladrá a 4,0 mm** el agujero del eje |
| `PortaIman_V3A` | 1 | 2 | PLA | Alojamiento del imán sobre la cama | **Taladrá a 4,0 mm** el agujero del eje |
| `SoporteSensor_V3A` | 1 | 2 | PLA | Bandeja sobre la cama, pata hacia arriba | — |
| **Total** | **13** | **26** | | | |

**Nota sobre los discos:** el contacto con los pines llega a 59–81 MPa con 8,4 N·m de salida, cerca de la resistencia a compresión del PLA impreso. Para los primeros ensayos alcanza con PLA. Si vas a sostener carga o ves desgaste en los lóbulos, reimprimí los discos en PA o PA-CF.

**Taladrado:** a mano o en taladro de banco, a baja velocidad para no derretir el PLA. El agujero de Ø3,8 es piloto: así el pasador entra a presión aunque tu impresora achique distinto.

**Configuración de impresión sugerida** (recomendación general de FDM, no ensayada con estas piezas; confirmala con las probetas):

- Piezas que transmiten carga o llevan asientos (carcasa, discos, porta-pines, anillo, alojamiento, brida): 4 a 5 perímetros, 40 a 50 % de relleno, capa de 0,2 mm o menos.
- Piezas chicas o del encoder (leva, separador, engranaje, porta-imán, bandeja): 3 perímetros, 30 % de relleno. Las piezas chicas salen casi macizas igual.
- El presupuesto de masa (`presupuesto_7dof.py`) supone 3 perímetros y 30 % de relleno. Si imprimís más denso, el brazo pesa un poco más.

### Para montarlos en el brazo (no son del actuador)

| Pieza | Cantidad | Uso |
|---|---:|---|
| `SoporteBanco_V3A` | 1 | Fija el actuador del hombro a la mesa |
| `Bicep_V3A` | 1 | Une la brida del hombro con el actuador del codo |
| `Antebrazo_V3A` | 1 | Une la brida del codo con la pinza |
| `TapaMotor_V3A` | 2 | Una por motor, en **PETG** |
| `CanalBicep_V3A`, `CanalAntebrazo_V3A` | 1 + 1 | Tapas de los canales de cables |

El soporte de banco y el bícep **se calzan durante el armado del actuador**, antes de poner la brida: su agujero Ø56 no deja pasar la brida Ø62. La pinza tiene su propia lista en [guia-brazo-v3a-armado.md](guia-brazo-v3a-armado.md).

## 3. Componentes a comprar

### Mecánica del actuador

| Componente | Norma | Por actuador | Total (2) | Dónde va |
|---|---|---:|---:|---|
| Pasador cilíndrico **templado** 4 m6 × 24 | ISO 8734 (DIN 6325) | 37 | **74** | 31 en el anillo de la carcasa y 6 de salida. Comprá unos de repuesto |
| Rodamiento 6806-2RS (30 × 42 × 7) | ISO 15 | 2 | 4 | Salida |
| Rodamiento 6000-2RS (10 × 26 × 8) | ISO 15 | 2 | 4 | Uno dentro de cada disco |
| Rodamiento MR148 (8 × 14 × 4) | ISO 15 | 1 | 2 | Apoyo de la leva en la carcasa |
| Rodamiento 684ZZ (4 × 9 × 4) | ISO 15 | 2 | 4 | Eje del encoder |
| Pasador cilíndrico 4 m6 × 16, **inoxidable A1** | ISO 2338 | 1 | 2 | Eje del encoder. Tiene que ser inoxidable austenítico para no desviar el campo del imán |
| Tornillo Allen M4 × 50 | ISO 4762 | 4 | 8 | Orejas: atraviesan soporte o bícep, alojamiento, carcasa y adaptador |
| Tornillo Allen M4 × 25 | ISO 4762 | 4 | 8 | Brida al porta-pines |
| Tuerca hexagonal M4 | ISO 4032 | 14 | 28 | 4 del porta-pines, 4 de las orejas, 6 cautivas en la brida |
| Tornillo Allen avellanado M3 × 8 | ISO 10642 | 4 | 8 | Motor al adaptador |
| Tornillo Allen M3 × 10 | ISO 4762 | 2 | 4 | Bandeja del sensor a la lengüeta |
| Tuerca hexagonal M3 | ISO 4032 | 2 | 4 | Bandeja del sensor |

### Motor, encoder y electrónica

| Componente | Por actuador | Total (2) | Nota |
|---|---:|---:|---|
| Motor paso a paso NEMA 17 de 40 mm, eje Ø5 con plano | 1 | 2 | Unos 0,4 N·m de retención (por ejemplo 17HS4401). El plano del eje tiene que empezar a 12 mm o menos de la cara del motor |
| Imán de neodimio Ø6 × 2,5 **magnetizado diametralmente** | 1 | 2 | Suele venir con la placa del sensor. Uno axial no sirve |
| Placa de sensor magnético **MT6701** (hasta 25 × 25 mm) | 1 | 2 | Leelos por SSI. **No uses dos AS5600 en el mismo bus I²C**: tienen la dirección fija 0x36. Si usás AS5600, que sea AS5600L o un bus por sensor |
| Driver TMC2209 | 1 | 2 | Uno por motor |
| Microcontrolador ESP32 o Raspberry Pi Pico | — | 1 | Compartido |
| Fuente de 12 a 24 V | — | 1 | Para los motores |

### Para el brazo

| Componente | Cantidad | Uso |
|---|---:|---|
| Tornillo Allen M4 × 16 (ISO 4762) | 12 | Bícep a la brida del hombro (6) y antebrazo a la brida del codo (6) |
| Tornillo Allen M3 × 20 (ISO 4762) y tuerca M3 | 2 + 2 | Abrazadera de cada tapa de motor |
| M6 con tuerca | 4 | Soporte de banco a la mesa (o 2 sargentos) |

### Herramientas e insumos

- Broca de 4,0 mm (HSS) y un taladro de banco o atornillador a baja velocidad.
- Llaves Allen de 2, 2,5 y 3 mm.
- Retenedor tipo Loctite 638 o cianoacrilato, por si un pasador queda flojo.
- Pegamento para el imán (cianoacrilato o epoxi).
- Calibre, y una tarjeta o calibre de hojas de 1 mm para ajustar la distancia del imán al chip.

## 4. Orden sugerido

1. Imprimí las probetas y ajustá `FIT` y `PILOT_D` si hace falta.
2. Imprimí **un** actuador completo y armalo siguiendo [guia-v3a30e.md](guia-v3a30e.md#armado-diferencias-con-el-301).
3. Hacé los ensayos de la [guía del V3A](guia-v3a-componentes-ensamble-ensayos.md) en el soporte de banco: juego, torque sin perder pasos, temperatura. Leé el encoder mientras tanto.
4. Si todo anda, imprimí el segundo actuador y las piezas del brazo.

## Pendientes conocidos

- **Holgura de los pines de salida en el disco:** es de 0,05 mm radiales (viene del 30:1). En FDM puede trabar. Si al armar los discos no giran suave con los pines de salida puestos, avisá y la subo a unos 0,15 mm.
- **La placa del sensor no está modelada:** la bandeja es plana y regulable porque no hay un plano confiable de las placas comerciales.
- **`Brazo_V3A.STEP` todavía muestra los actuadores 19:1.** Por fuera los 30E miden lo mismo, salvo el brazo del sensor, y ya se verificaron contra el soporte, el bícep y el antebrazo.
