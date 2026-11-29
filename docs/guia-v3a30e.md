# Actuador V3A 30:1 con encoder (30E)

Variante del [V3A 30:1](guia-v3a30.md) con dos cambios:

1. **Pines de salida de acero apoyados en los dos extremos.** Resuelve el límite de 0,4–0,8 N·m que tenían los pines de PLA del porta-pines.
2. **Encoder absoluto de salida.** Usa un engranaje 1:1 al costado, un imán y un sensor MT6701 o AS5600.

**Estado:** verificado en el modelo, sin imprimir ni ensayar.

## Las dos versiones

`ActuadorHombro30E_V3A` y `ActuadorCodo30E_V3A` usan **exactamente las mismas piezas**. Solo cambia la posición de los 4 tornillos M4×50 de las orejas, porque aprietan placas de distinto espesor:

| Versión | Placa bajo las cabezas de las orejas | Sensor |
|---|---|---|
| Hombro | Soporte de banco, 6 mm | A 45°, del lado opuesto al pie del soporte |
| Codo | Bícep, 8 mm | A 45°, del lado opuesto al hombro |

El alojamiento se puede montar girado de a 90°, así que el sensor queda en 45°, 135°, 225° o 315°. Se eligió 45° en los dos actuadores. En esa posición no choca con el soporte, el bícep, sus canales de cable, el antebrazo ni la tapa del motor en toda la vuelta de la salida.

## Por qué el encoder va al costado

Sobre el eje de salida no hay nada fijo. Arriba giran el porta-pines, la brida y el eslabón, y abajo gira la leva a la velocidad del motor. Por eso la brida lleva 60 dientes y engrana con un engranaje igual montado al costado, que lleva el imán. Como la relación es 1:1, el sensor lee el ángulo de la salida directamente: es absoluto en toda la vuelta y no hace falta homing.

**El engranaje del sensor gira al revés que la salida.** En el firmware: `ángulo_salida = cero − ángulo_sensor`.

## Qué cambia respecto del 30:1

| Pieza | 30:1 | 30E |
|---|---|---|
| Porta-pines | 6 pines de PLA Ø4 en voladizo, plato Ø42 × 2 | Plato Ø51 × 2,5 con 6 agujeros. Los pines son de acero ISO 8734 4 m6 × 24 a presión. |
| Anillo inferior | — | `AnilloPines30E_V3A`: anillo Ø27–Ø45 × 2,7 bajo el disco inferior, que sostiene la otra punta de los 6 pines |
| Carcasa | Base lisa | `Stator30E_V3A`: ranura Ø26–Ø46 de 1,5 mm de profundidad en la base, donde va el anillo |
| Brida | Ø62 lisa | `OutputFlange30E_V3A`: 60 dientes m1 desde z 46,6 hasta la cara del eslabón |
| Alojamiento | Sin brazo | `BearingHousing30E_V3A`: brazo a 45° con el buje de dos 684ZZ y una lengüeta para la bandeja del sensor |
| Encoder | — | `EngranajeSensor_V3A`, eje 4 × 16 inoxidable, `PortaIman_V3A`, imán Ø6 × 2,5 y `SoporteSensor_V3A` |

El resto es igual al 30:1: los discos, la leva, los 31 pines del anillo, los rodamientos del reductor, el adaptador del motor y el separador.

## Archivos

| Archivo | Contenido |
|---|---|
| `STEP/scripts/actuator_v3a30e.py` | Genera y verifica todo lo de abajo. Tarda unos 5 minutos. |
| `STEP/scripts/probeta_ajustes_v3a.py` | Probetas para calibrar los ajustes en tu impresora (ver Impresión) |
| `STEP/piezas/*.STEP` | 11 piezas nuevas, cada una de un solo cuerpo |
| `STEP/legado/30E/ActuadorHombro30E_V3A.STEP`, `STEP/legado/30E/ActuadorCodo30E_V3A.STEP` | Actuadores armados, 89 instancias cada uno |
| `STEP/legado/30E/BOM_ActuatorV3A30E.csv` | Lista de materiales por actuador |
| `STEP/legado/30E/ensamblaje_sw/colocaciones_v3a30e.csv` | Colocaciones de las dos versiones para la macro |
| `STEP/legado/30E/ArmarActuador_V3A30E.bas` | Macro de SolidWorks: crea los SLDPRT que faltan y los dos SLDASM |

Para regenerar todo:

```bash
python STEP/scripts/actuator_v3a30e.py    # lee STEP/fuente/ActuatorV3.STEP
```

Antes tienen que existir los `piezas/*.STEP` del V3A y del 30:1, que generan `exportar_piezas_v3a.py` y `actuator_v3a30.py`.

## SolidWorks

1. Copiá a la máquina con Windows la carpeta `STEP/legado/30E/` completa (trae su `piezas/` y `ensamblaje_sw/`).
2. Abrí Herramientas > Macro > Nueva y guardala como `STEP\legado\30E\ArmarActuador_V3A30E.swp`.
3. En el editor VBA: Archivo > Importar archivo > `ArmarActuador_V3A30E.bas`. Borrá el módulo vacío y ejecutá `main`.

La macro arma `ensamblaje_sw\ActuadorHombro30E_V3A.SLDASM` y `ensamblaje_sw\ActuadorCodo30E_V3A.SLDASM`. Si un SLDPRT ya existe, no lo vuelve a convertir.

## Compras por actuador (además del V3A)

| Componente | Cantidad | Uso |
|---|---:|---|
| Pasador cilíndrico templado ISO 8734 (DIN 6325) 4 m6 × 24 | **37** | 31 en el anillo y 6 de salida |
| Rodamiento 684ZZ (4 × 9 × 4) | 2 | Eje del encoder |
| Pasador cilíndrico ISO 2338 4 m6 × 16, **inoxidable A1** | 1 | Eje del encoder. Es inoxidable para no desviar el campo del imán. |
| Imán de neodimio Ø6 × 2,5 **magnetizado diametralmente** | 1 | Es el que suelen traer las placas AS5600 y MT6701 |
| Placa del sensor MT6701 o AS5600, de hasta 25 × 25 mm | 1 | No está modelada (ver límites) |
| Tornillo ISO 4762 M3 × 10 y tuerca ISO 4032 M3 | 2 + 2 | Bandeja del sensor |
| Tornillo ISO 4762 M4 × 50 | 4 | Orejas (los mismos del brazo V3A) |

**Si usás dos sensores en el mismo bus I²C, no compres AS5600.** Su dirección es fija (0x36), así que dos AS5600 en un mismo bus chocan. Hay tres salidas:

- **MT6701 por SSI** (recomendado), que además tiene 14 bits contra 12.
- **AS5600L**, que permite cambiar la dirección.
- Un bus I²C separado para cada sensor.

## Impresión

| Pieza | Orientación | Nota |
|---|---|---|
| `BearingHousing30E_V3A` | Base sobre la cama | **Lleva soportes** bajo el brazo (z 37), el buje y la lengüeta |
| `OutputFlange30E_V3A` | Como la brida del V3A | Los dientes salen sin soportes |
| `EngranajeSensor_V3A` | Cara superior sobre la cama | Esa cara es plana; el cuello de apoyo queda arriba |
| `AnilloPines30E_V3A`, `OutputCarrier30E_V3A`, `Stator30E_V3A` | Como en el 30:1 | |
| `PortaIman_V3A` | Alojamiento del imán sobre la cama | |
| `SoporteSensor_V3A` | Bandeja sobre la cama, pata hacia arriba | |

**Agujeros de pasador: imprimir y taladrar.** El plato del porta-pines, el anillo, el cubo del engranaje del sensor y el porta-imán salen con agujeros piloto de **Ø3,8** (`PILOT_D`). Después de imprimir, pasales una **broca de 4,0 mm** a mano o en taladro de banco, a baja velocidad para no derretir el PLA. Así el agujero queda a medida sin importar cuánto achica tu impresora, y el pasador 4 m6 (+0,004 a +0,012) entra a presión. Las verificaciones de interferencia del script usan las piezas ya taladradas a Ø4,0. Si un pasador queda flojo, pegalo con Loctite 638 o cianoacrilato.

### Antes de imprimir el actuador: probetas de ajuste

`STEP/scripts/probeta_ajustes_v3a.py` genera dos probetas en `STEP/piezas/`. Imprimilas con el mismo material y los mismos ajustes que vas a usar en el actuador, planas sobre la cama y sin soportes. Cada agujero o cubo tiene grabado su diámetro.

| Probeta | Qué prueba |
|---|---|
| `ProbetaAsientos42_V3A` (100 × 116 mm) | 4 asientos del 6806: Ø42,0 / 42,1 / 42,2 / 42,3 |
| `ProbetaAjustes_V3A` (158 × 140 mm) | Cubos Ø30 (aro interior del 6806) y Ø8 (MR148) a −0,0/−0,1/−0,2/−0,3; asientos Ø26 (6000), Ø14 (MR148) y Ø9 (684) a +0,0/+0,1/+0,2/+0,3; pilotos Ø3,6 a Ø3,9 para taladrar a 4,0; Ø4,0 y Ø4,1 de referencia |

Cómo leerlas:

1. **Asientos:** el bueno es el que deja entrar el rodamiento a presión con el pulgar y no lo suelta boca abajo. `FIT` = ese diámetro − el nominal.
2. **Cubos:** el aro interior tiene que entrar deslizando, sin juego.
3. **Pilotos:** taladrá a 4,0 y meté un pasador. El piloto más grande que todavía deja el pasador firme es el `PILOT_D` que conviene usar.
4. **Ø4,1:** es la ranura de los pines del anillo; el pasador tiene que girar libre.

Si el `FIT` que da la probeta no es 0,1, cambialo en `actuator_v3a_salida.py` y regenerá todas las piezas, empezando por `exportar_piezas_v3a.py`. `PILOT_D` está en `actuator_v3a30e.py`.

## Armado (diferencias con el 30:1)

1. **Anillo:** con la carcasa vacía y los 31 pasadores del anillo puestos, apoyá el anillo en la ranura de la base.
2. **MR148, leva y discos:** igual que en el 30:1. El disco inferior va con la cara marcada hacia abajo y el superior dado vuelta.
3. **Pines de salida:** taladrá a 4,0 los agujeros del plato y del anillo, y metelos a presión en el plato del porta-pines, desde abajo, hasta que queden al ras de la cara superior.
4. **Porta-pines:** bajalo con los 6806 y el alojamiento como en el V3A. Girá el anillo con un destornillador fino por los agujeros de los discos hasta que los 6 pines entren en el anillo. Los pines no se pueden salir: arriba los frena el 6806 y abajo el fondo de la ranura.
5. **Encoder, antes de poner la brida:**
   1. Mete un 684ZZ en cada lado del buje.
   2. Taladrá a 4,0 el agujero del engranaje y el del porta-imán. Metele el eje al engranaje a presión, al ras de la cara superior.
   3. Pasá el eje desde arriba por los dos rodamientos.
   4. Desde abajo, mete el porta-imán a presión hasta que su cuello apoye en el aro interior.
   5. Pegá el imán en el porta-imán. La orientación no importa.
   6. Comprobá que el engranaje gire libre, sin juego axial.
6. **Brida:** bajala desde arriba. Los dientes entran en el engranaje del sensor de costado; girá un poco el engranaje para que entren.
7. **Sensor:**
   1. Pegá la placa en la bandeja (o sujetala con dos precintos por las ranuras), con el chip sobre la cruz marcada.
   2. Atornillá la bandeja a la lengüeta con los M3 × 10.
   3. Ajustá la altura en las ranuras (±2 mm) hasta dejar **1 mm entre el imán y el chip**; una tarjeta o un calibre de hojas sirve como medida.
   4. Apretá los tornillos.
8. **Cero:** con la articulación en su posición de referencia, guardá la lectura del sensor como `cero`.

## Verificaciones del modelo

Todas salen de `actuator_v3a30e.py`, en las dos versiones:

| Verificación | Resultado |
|---|---|
| Interferencias 3D en la pose de referencia | Ninguna |
| Salida girada 17°, 120° y 233°, con la leva y los discos en la posición que corresponde | Ninguna |
| Reductor con la leva en otras tres posiciones | Ninguna |
| Engrane brida–sensor en un paso de diente, de a 0,5° | Sin choque |
| Juego del engrane | 0,24° libres hacia cada lado desde la posición nominal (0,125 mm menos de espesor por diente) |
| Hombro: soporte de banco fijo y bícep con su canal girando una vuelta de a 15° | Sin choque |
| Codo: bícep y canal fijos, antebrazo con su canal girando una vuelta de a 15° | Sin choque |
| Motor y tapa | Sin choque |
| Cada STEP nuevo | Un solo cuerpo |

## Cargas estimadas

Fuerzas calculadas con Blanche y Yang (1989), suponiendo que cada disco toma el 55 % del torque. Cada pin se calcula como una viga simplemente apoyada en el anillo (z 0,25) y en el plato (z 22,25), con la carga en el centro del disco inferior. El contacto con el agujero de Ø5,4 del disco es de Hertz entre cilindros conformes.

| Torque de salida | Fuerza por pin de salida | Flexión del pin (acero) | Aplastamiento en el anillo / plato | Contacto pin–disco (PLA) |
|---:|---:|---:|---:|---:|
| 2,0 N·m | 41 N | 28 MPa | 2,8 / 1,1 MPa | 29 MPa |
| 4,6 N·m | 94 N | 63 MPa | 6,4 / 2,4 MPa | 44 MPa |
| 8,4 N·m | 171 N | 116 MPa | 11,7 / 4,5 MPa | 59 MPa |

El pin de acero templado tiene margen de sobra. El punto débil pasa a ser el PLA de los discos, tanto en el contacto con los pines de salida (59 MPa a 8,4 N·m) como en el contacto con los pines del anillo (81 MPa, ver la guía del 30:1). Los dos están cerca de la resistencia a compresión del PLA impreso. El hombro necesita unos 4,9 N·m con el brazo extendido; a ese torque los valores son los de la fila de 4,6 N·m, un poco más altos.

## Límites conocidos

- **La placa del sensor no está modelada.** No encontré un plano con la posición de los agujeros ni la del chip de las placas comerciales; la de AS5600 de 23 × 23 mm solo publica el tamaño y el diámetro de los agujeros, 3,7 mm ([Tinytronics](https://www.tinytronics.nl/en/sensors/magnetic-field/as5600-magnetic-angle-sensor-encoder-module)). Por eso la bandeja es plana, admite placas de hasta 25 × 25 y tiene la altura regulable. Lo que importa es que el chip quede centrado bajo el imán.
- **Entrehierro:** 1 mm es el valor nominal. Confirmá el rango en la hoja de datos de tu placa y ajustalo con las ranuras.
- **Juego del engrane:** ±0,24° entran en la medición, sumados a la deformación del brazo del alojamiento. Esa deformación no está calculada. El engranaje del sensor tiene 3,4 mm de ancho de diente, y solo tiene que vencer el rozamiento de dos 684ZZ.
- **684ZZ:** el cuello de apoyo de Ø5,2 sale del dato d_b máx. de NSK para el 684AZZ ([NSK](https://www.nsk.com/engineering/684azz1mc3p6-apn.html)). Confirmalo con la marca que compres.
- **Base de la carcasa:** en la ranura queda de 1,5 mm. Está apoyada en toda su superficie sobre el adaptador del motor.
- **El brazo armado (`Brazo_V3A`) todavía usa los actuadores 19:1.** Para cambiarlos por los 30E hay que adaptar `exportar_brazo_v3a.py`.
- **Valores de catálogo que hay que confirmar:** propiedades del PLA, resistencia entre capas y medidas de la placa del sensor.
