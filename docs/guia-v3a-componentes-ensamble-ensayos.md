# Actuador V3A: componentes, ensamble y ensayos

Guía para armar y probar el actuador V3 corregido (V3A) y las piezas del brazo generadas el 14 de noviembre de 2026. Las piezas están en `STEP/piezas/`, una por archivo.

**Estado del diseño:** las piezas se verificaron sin interferencias en el modelo, pero todavía no se imprimieron ni se ensayaron. Tratá las medidas de ajuste y los torques como punto de partida.

## 1. Piezas impresas

### Por cada actuador

| Pieza | Archivo | Origen |
| --- | --- | --- |
| `Stator` (con sus 20 pines) | Tu modelo de SolidWorks | Sin cambios |
| `CycloidalGear` × 2 | Tu modelo de SolidWorks | Sin cambios |
| `ShaftCam_V3A` | `STEP/piezas/ShaftCam_V3A.STEP` | Tu leva con agujero en D: hay que reimprimirla |
| `OutputCarrier_V3A` | `STEP/piezas/OutputCarrier_V3A.STEP` | Nueva; reemplaza a `Output` |
| `BearingHousing_V3A` | `STEP/piezas/BearingHousing_V3A.STEP` | Nueva; reemplaza a `TopStator` |
| `BearingSpacer_V3A` | `STEP/piezas/BearingSpacer_V3A.STEP` | Nueva |
| `OutputFlange_V3A` | `STEP/piezas/OutputFlange_V3A.STEP` | Nueva |
| `MotorAdapter_V3A` | `STEP/piezas/MotorAdapter_V3A.STEP` | Nueva |

Ya no se usan `Output`, `TopStator` ni el rodamiento 14×8×4 de arriba.

El actuador armado completo está en `STEP/brazo/ActuatorV3A_Completo.STEP`, para usarlo de referencia mientras armás.

**Material del adaptador de motor:** la cara de un paso a paso puede superar los 50 °C y el PLA se ablanda cerca de los 60 °C. Imprimí `MotorAdapter_V3A` en PETG o ABS si podés; si lo hacés en PLA, vigilá su temperatura en los ensayos.

### Piezas del brazo y del banco

| Pieza | Archivo | Uso |
| --- | --- | --- |
| Soporte de banco | `STEP/piezas/SoporteBanco_V3A.STEP` | Sostiene un actuador con el eje horizontal |
| Eslabón de prueba | `STEP/legado/V3A_salida/Eslabon_V3A.STEP` | Palanca de 200 mm para colgar pesas |
| Bícep | `STEP/piezas/Bicep_V3A.STEP` | Une la brida del hombro con el actuador del codo |
| Antebrazo | `STEP/piezas/Antebrazo_V3A.STEP` | Une la brida del codo con la pinza |

## 2. Componentes comprados

### Por cada actuador

| Componente | Cantidad | Dónde va |
| --- | ---: | --- |
| Rodamiento 6806-2RS (30×42×7) | 2 | Salida, dentro de `BearingHousing_V3A` |
| Rodamiento 6000-2RS (10×26×8) | 2 | Uno en cada disco cicloidal |
| Rodamiento MR148 (8×14×4) | 1 | Apoyo inferior de la leva, en la base del `Stator` |
| Tornillo M4×25 cabeza cilíndrica Allen (ISO 4762) | 4 | Unen la brida con el porta-pines |
| Tornillo M4 cabeza cilíndrica Allen, largo según montaje | 4 | Orejas: atraviesan todo el actuador |
| Tuerca M4 (ISO 4032) | 14 | 4 del cubo, 4 de las orejas, 6 cautivas en la brida |
| Tornillo M3×8 cabeza avellanada (ISO 10642) | 4 | Motor al adaptador |
| Motor NEMA 17 con eje en D | 1 | — |

El largo de los 4 tornillos de las orejas depende de lo que se apoye sobre el alojamiento:

| Montaje | Tornillo de orejas |
| --- | --- |
| Actuador solo | M4×40 |
| Con soporte de banco (placa de 6 mm) | M4×45 |
| Con bícep (placa de 8 mm) | M4×50 |

No uses arandelas en estos tornillos ni en los de los eslabones: los largos están calculados sin ellas.

### Por cada pieza del brazo

| Pieza | Componentes |
| --- | --- |
| Soporte de banco | 4 tornillos M6 con tuerca para fijarlo a la mesa, o 2 sargentos. Comparte los 4 M4×45 de las orejas |
| Eslabón de prueba | 6 tornillos M4×16; un gancho o cáncamo M6 para las pesas |
| Bícep | 6 tornillos M4×16 en el hombro; en el codo comparte los 4 M4×50 de las orejas |
| Antebrazo | 6 tornillos M4×16; 4 tuercas M5 cautivas y un pasador Ø5 para la pinza. El largo de los tornillos M5 depende de la pinza |

Con los M4×16 la punta queda al ras por debajo de la brida. No uses tornillos más largos: solo hay 1 mm de luz hasta el alojamiento.

### Totales

| Componente | Un actuador en banco con eslabón | Hombro + codo con bícep y antebrazo |
| --- | ---: | ---: |
| 6806-2RS | 2 | 4 |
| 6000-2RS | 2 | 4 |
| MR148 | 1 | 2 |
| M4×16 | 6 | 12 |
| M4×25 | 4 | 8 |
| M4×45 | 4 | 4 |
| M4×50 | — | 4 |
| Tuerca M4 | 14 | 28 |
| M3×8 avellanado | 4 | 8 |
| Tuerca M5 | — | 4 |
| M6 con tuerca | 4 | 4 |
| Motor NEMA 17 | 1 | 2 |

### Electrónica para los ensayos

- Microcontrolador (ESP32 o Raspberry Pi Pico).
- Driver de paso a paso (TMC2209 o similar).
- Fuente de 12 a 24 V acorde al driver.
- Un medio para cortar la alimentación a mano.
- Termómetro de contacto o infrarrojo.

El V3A no tiene soporte para encoder de salida. Por ahora el ángulo se mide por fuera, con marcas, un transportador o un inclinómetro apoyado en el eslabón.

### Herramientas

- Llaves Allen de 2 mm (M3 avellanado), 3 mm (M4) y 5 mm (M6).
- Calibre.
- Grasa de litio o con PTFE para los pines y los discos.

## 3. Ensamble

### Antes de empezar

1. Medí con calibre los alojamientos impresos: Ø42,1 para los 6806, Ø26,1 para los 6000 y Ø14,1 para el MR148. El cubo del porta-pines debe medir Ø29,9.
2. Probá cada rodamiento en su alojamiento. Debe entrar a presión de mano; si hace falta martillar, repasá el alojamiento.
3. Probá el eje del motor en la leva. El plano del eje tiene que empezar a 12 mm o menos de la cara del motor.

### Paso 1: motor y adaptador

1. Apoyá `MotorAdapter_V3A` sobre la cara del motor, con el resalte Ø22 del motor dentro del agujero central.
2. Los avellanados quedan del lado opuesto al motor.
3. Atornillá con los 4 M3×8 avellanados. Las cabezas deben quedar al ras.

### Paso 2: núcleo del reductor

1. Meté el MR148 en el agujero central de la base del `Stator`.
2. Meté un 6000 en cada disco cicloidal.
3. Colocá el disco inferior en la leva **desde el extremo de abajo**, hasta la excéntrica inferior. El collar del medio de la leva no deja pasar el rodamiento desde arriba.
4. Bajá la leva con el disco dentro del `Stator`: el extremo Ø8 entra en el MR148 y el disco engrana con los pines.
5. Colocá el disco superior desde arriba sobre la excéntrica superior. Giralo hasta que engrane con los pines **y** sus 6 agujeros Ø6 queden alineados con los del disco inferior, mirando desde arriba.
6. Engrasá apenas los pines y los lóbulos de los discos.

### Paso 3: salida

1. Meté 4 tuercas M4 en los alojamientos hexagonales de la cara inferior de `OutputCarrier_V3A` (el lado de los pines).
2. Meté un 6806 en `BearingHousing_V3A` desde abajo, hasta el nervio.
3. Con el alojamiento apoyado sobre su base, dejá caer `BearingSpacer_V3A` por arriba: queda en el hueco del nervio, sobre el aro interior del primer rodamiento.
4. Meté el segundo 6806 desde arriba, hasta el nervio.
5. Pasá el cubo del porta-pines desde abajo por los dos rodamientos y el separador.
6. **Si vas a usar soporte de banco o bícep, colocalo ahora** sobre el cuerpo del alojamiento: su agujero Ø56 no deja pasar la brida.
7. Meté 6 tuercas M4 en los alojamientos de la cara inferior de `OutputFlange_V3A`.
8. Apoyá la brida sobre el cubo y atornillá con los 4 M4×25 desde arriba.
9. Apretá de a poco y en cruz. La brida debe girar libre y sin juego; si se frena, aflojá un poco.

### Paso 4: cierre

1. Apoyá el `Stator` sobre el adaptador, con el eje del motor dentro de la leva y el plano alineado.
2. Bajá el conjunto de salida sobre el `Stator`: los 6 pines entran en los agujeros Ø6 de los dos discos. Girá un poco la brida si no entran.
3. Pasá los 4 tornillos M4 de las orejas desde arriba: atraviesan soporte o bícep (si hay), alojamiento, orejas del `Stator` y adaptador.
4. Poné las tuercas por debajo del adaptador y apretá en cruz, con poca fuerza: las orejas del `Stator` tienen paredes de 0,5 mm.

### Paso 5: eslabón

1. Apoyá el eslabón, bícep o antebrazo sobre la brida.
2. Atornillá con 6 M4×16 a las tuercas cautivas.

## 4. Ensayos

El protocolo completo, con criterios de corte y tabla de registro, está en `guia-v3-pruebas-y-diseno-brazo.md`. Lo que sigue es la secuencia adaptada al V3A.

**Datos para las cuentas:** la reducción es 19:1 (20 pines, 19 lóbulos) y la salida gira en sentido contrario al motor. Con un motor de 200 pasos y micropasos de 1/16, una vuelta de salida son 60 800 micropasos, y cada micropaso mueve la salida 0,0059°.

### Seguridad

- Fijá el soporte a la mesa con los M6 o con sargentos antes de energizar.
- Poné el frente del soporte al ras del borde de la mesa: el eslabón barre 210 mm de radio y el eje queda a 70 mm de altura.
- Sostené la carga antes de deshabilitar el driver o cortar la alimentación: el reductor puede ceder y dejar caer el brazo.
- No acerques las manos al eslabón con el motor energizado.

### Ensayo 0: giro a mano

Antes de conectar el motor (sin el paso 1 hecho, o con el motor sin energizar):

1. Girá la leva o el eje del motor a mano.
2. La brida debe dar una vuelta cada 19 vueltas de entrada, en sentido contrario.
3. No debe haber puntos duros ni ruidos. Si los hay, desarmá y revisá la alineación de los discos y el apriete de la brida.

### Ensayo 1: marcha en vacío

1. Ajustá la corriente del driver según la ficha del motor.
2. Sin eslabón, hacé girar el motor a 1 vuelta por segundo (3200 micropasos por segundo), 5 minutos en cada sentido.
3. Registrá ruido y temperatura del motor, del adaptador y del `Stator`.
4. Cortá si alguna pieza de PLA pasa de 45 °C.

### Ensayo 2: relación de reducción

1. Hacé una marca en la brida y otra en el alojamiento.
2. Comandá 60 800 micropasos.
3. La brida debe dar exactamente una vuelta y volver a la marca. Si no coincide, hay pasos perdidos o la relación no es 19:1.

### Ensayo 3: juego

1. Montá el eslabón de prueba y dejá el motor energizado y quieto.
2. Empujá suavemente la punta hacia un lado y hacia el otro, y medí cuánto se mueve el agujero de carga.
3. A 200 mm, cada 1 mm de movimiento equivale a 0,29° de juego.

### Ensayo 4: repetibilidad

1. Marcá una posición de la punta del eslabón.
2. Mové la salida 90° y volvé, 10 veces, siempre llegando desde el mismo lado.
3. Registrá el desvío respecto de la marca en cada vuelta.

### Ensayo 5: carga progresiva

Con el eslabón horizontal, el torque en la salida es el de la pesa más unos 0,07 N·m del peso propio del eslabón (estimado).

| Pesa en el agujero de carga | Torque de la pesa |
| ---: | ---: |
| 100 g | 0,20 N·m |
| 250 g | 0,49 N·m |
| 500 g | 0,98 N·m |
| 1 kg | 1,96 N·m |
| 2 kg | 3,92 N·m |

Para cada escalón:

1. Colgá la pesa con el eslabón hacia abajo.
2. Levantá despacio hasta la horizontal y sostené 30 segundos.
3. Volvé a la posición inicial y verificá que llegue a la marca (sin pasos perdidos).
4. Registrá temperatura, ruidos y cualquier deformación visible.
5. Pasá al escalón siguiente solo si todo salió bien.

Detené el ensayo ante pasos perdidos, ruido nuevo, capas que se separan, tornillos flojos o piezas de PLA a más de 45 °C. No busques el máximo forzando hasta que se trabe o se rompa.

El último escalón que pasa sin problemas es el torque sostenido de referencia para decidir si el mismo actuador sirve en el codo y en el hombro.

## 5. Pendientes

- **Apoyos del 6806:** los diámetros de apoyo (32 mm mínimo en el aro interior, 40 mm máximo en el exterior) no se confirmaron contra la ficha del fabricante.
- **Eje del motor:** se supuso 4,5 mm de espesor sobre el plano. Falta medirlo.
- **Encoder de salida:** no hay soporte diseñado.
- **Pinza:** sin generar hasta elegir el servo.
- **Hombro:** la estimación estática da unos 4,9 N·m con 0,5 kg de carga, al límite de lo que puede dar un NEMA 17 con 19:1.
- **Resistencia en PLA:** ninguna pieza tiene cálculo validado; depende de estos ensayos.
