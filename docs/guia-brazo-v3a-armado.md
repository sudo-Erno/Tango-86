# Brazo V3A: lista de materiales y armado completo

Brazo de 2 articulaciones (hombro y codo) con pinza paralela. Cada articulación es un actuador cicloidal ActuatorV3A (19:1) con motor NEMA 17; la pinza usa un servo MG996R.

Archivos de referencia, en `STEP/brazo/` (las piezas sueltas también están en la biblioteca `STEP/piezas/`):

| Archivo | Contenido |
|---|---|
| `Brazo_V3A.STEP` | Brazo completo armado: 41 piezas distintas, 150 instancias |
| `BOM_Brazo_V3A.csv` | Esta lista de materiales en formato de planilla |
| `piezas/` | Un STEP por pieza |
| `ArmarBrazo_V3A.bas` | Macro de SolidWorks que arma el brazo con SLDPRT y SLDASM nativos |
| `ActuatorV3A_Completo.STEP` | Un actuador solo |
| `Pinza_V3A.STEP` | La pinza sola |

El armado interno del actuador y sus ensayos están en `guia-v3a-componentes-ensamble-ensayos.md`. Esta guía los referencia y agrega todo lo demás.

**Estado:** el diseño está verificado por cálculo (sin interferencias en el modelo), pero todavía no se imprimió ni se armó ninguna pieza.

## 1. Lista de materiales

### Piezas impresas (35 en total)

| Pieza | Cantidad | Dónde va |
|---|---:|---|
| `Stator` | 2 | Actuadores |
| `CycloidalGear` | 4 | Actuadores (2 por actuador) |
| `ShaftCam_V3A` | 2 | Actuadores |
| `OutputCarrier_V3A` | 2 | Actuadores |
| `BearingHousing_V3A` | 2 | Actuadores |
| `BearingSpacer_V3A` | 2 | Actuadores |
| `OutputFlange_V3A` | 2 | Actuadores |
| `MotorAdapter_V3A` | 2 | Actuadores (PETG o ABS: está pegado al motor) |
| `SoporteBanco_V3A` | 1 | Base |
| `Bicep_V3A` | 1 | Hombro a codo |
| `Antebrazo_V3A` | 1 | Codo a pinza |
| `PinzaBase_V3A` | 1 | Pinza |
| `PinzaGuia_V3A` | 1 | Pinza |
| `PinzaRiel_V3A` | 2 | Pinza |
| `PinzaCremallera_V3A` | 2 | Pinza |
| `PinzaDedoA_V3A` | 1 | Pinza |
| `PinzaDedoB_V3A` | 1 | Pinza |
| `PinzaPinon_V3A` | 1 | Pinza |
| `PinzaCentrador_V3A` | 1 | Pinza |
| `TapaMotor_V3A` | 2 | Una por motor. Imprimir en PETG: el motor calienta |
| `CanalBicep_V3A` | 1 | Tapa del canal de cables del bícep |
| `CanalAntebrazo_V3A` | 1 | Tapa del canal de cables del antebrazo |

### Rodamientos

| Rodamiento | Medidas | Cantidad | Dónde va |
|---|---|---:|---|
| 6806-2RS | 30×42×7 | 4 | Salida de cada actuador (2 por actuador) |
| 6000-2RS | 10×26×8 | 4 | Dentro de cada disco cicloidal |
| MR148 | 8×14×4 | 2 | Apoyo de la leva en la base del `Stator` |

### Tornillería

| Elemento | Norma | Cantidad | Dónde va |
|---|---|---:|---|
| M4×50 Allen | ISO 4762 | 8 | Orejas de los dos actuadores (4 por actuador) |
| M4×25 Allen | ISO 4762 | 8 | Brida de salida al porta-pines (4 por actuador) |
| M4×16 Allen | ISO 4762 | 12 | Bícep a la brida del hombro (6) y antebrazo a la brida del codo (6) |
| Tuerca M4 | ISO 4032 | 28 | 14 por actuador: 4 del porta-pines, 4 de las orejas, 6 cautivas en la brida |
| M3×8 Allen avellanado | ISO 10642 | 8 | Motor al adaptador (4 por motor) |
| M5×16 Allen | ISO 4762 | 4 | Pinza al antebrazo |
| Tuerca M5 | ISO 4032 | 4 | Cautivas en la placa del antebrazo |
| Pasador 5×10 | ISO 2338 | 1 | Orienta la pinza en el antebrazo |
| M3×35 Allen | ISO 4762 | 4 | Tirantes de la pinza (riel + guía + base) |
| M3×16 Allen | ISO 4762 | 4 | Dedos a las cremalleras |
| M3×12 Allen | ISO 4762 | 1 | Piñón al eje del servo |
| M3×10 Allen | ISO 4762 | 4 | Servo a la base de la pinza |
| M3×20 Allen | ISO 4762 | 2 | Abrazadera de cada tapa de motor |
| Tuerca M3 | ISO 4032 | 14 | Pinza: 4 del servo, 4 de los tirantes, 4 de los dedos. Tapas de motor: 2 |
| M6 con tuerca | — | 4 | Soporte de banco a la mesa (o 2 sargentos) |

El actuador suelto usa M4×40 en las orejas. En el brazo esos tornillos atraviesan además el soporte de banco (6 mm) o el bícep (8 mm), por eso son M4×50 en los dos.

### Motores y electrónica

| Componente | Cantidad | Nota |
|---|---:|---|
| Motor NEMA 17 de 40 mm, eje Ø5 con plano | 2 | Uno por actuador, unos 0,4 N·m. En el modelo figura como envolvente nominal |
| Servo MG996R con horn redondo | 1 | Pinza |
| Driver TMC2209 | 2 | Uno por motor |
| Microcontrolador (ESP32 o Raspberry Pi Pico) | 1 | |
| Fuente de 12 a 24 V | 1 | Motores |
| Regulador de 5 a 6 V y 3 A | 1 | Servo; no alimentarlo desde el microcontrolador |

Los drivers, el microcontrolador y las fuentes no tienen modelo 3D.

### Herramientas

- Llaves Allen de 2 mm (M3 avellanado), 2,5 mm (M3), 3 mm (M4), 4 mm (M5) y 5 mm (M6).
- Llave fija de 7 mm (tuercas M4).
- Calibre.
- Taladro con mecha de 1,5 a 2 mm (agujeros de arrastre del piñón).
- Grasa de litio o con PTFE.

## 2. Cómo se une todo

```
Mesa
 └─ SoporteBanco_V3A            4×M6
     └─ Actuador de HOMBRO      orejas: 4×M4×50
         └─ brida (gira)
             └─ Bicep_V3A       6×M4×16
                 └─ Actuador de CODO     orejas: 4×M4×50
                     └─ brida (gira)
                         └─ Antebrazo_V3A   6×M4×16
                             └─ Pinza        4×M5×16 + pasador
```

Dos reglas que definen el orden de armado:

1. **El soporte de banco y el bícep se colocan durante el armado del actuador, no después.** Su agujero de Ø56 calza sobre el cuerpo del alojamiento (Ø54), y la brida (Ø62) no pasa por ese agujero.
2. **El motor se atornilla al adaptador antes de cerrar el actuador.** Las cabezas de los M3 quedan tapadas por el `Stator`.

Orientación del bícep:

- El extremo con **6 agujeros** va en la brida del hombro.
- El extremo con el **agujero grande de Ø56** va en el codo, sobre el alojamiento del actuador.
- Los nervios quedan del lado de las bridas, opuesto a los motores.

Con esto los dos motores quedan del mismo lado del brazo y la otra cara queda lisa.

## 3. Armado paso a paso

### Paso 0: verificación de piezas

1. Medí los alojamientos de rodamientos y probá cada rodamiento, como indica la guía del actuador (sección "Antes de empezar").
2. Medí el servo y compará con las medidas usadas en el diseño:

| Medida del MG996R | Valor usado | Tolerancia del diseño |
|---|---:|---|
| Ancho del cuerpo | 19,7 mm | ±0,15 mm: fija la distancia entre piñón y cremalleras |
| Base a cara inferior de las orejas | 26,8 mm | ±1,5 mm |
| Base a punta del eje | 42,9 mm | Junto con el horn, ±1,5 mm |
| Entre agujeros de las orejas | 49,5 × 10 mm | ±0,7 mm |

Si alguna queda fuera de tolerancia, hay que cambiar el valor en `STEP/scripts/pinza_v3a.py` y regenerar antes de imprimir.

### Paso 1: actuador de hombro con soporte de banco

Seguí la guía del actuador con estos cambios:

1. Pasos 1 y 2 de esa guía sin cambios: motor al adaptador y núcleo del reductor.
2. Paso 3, punto 6: antes de poner la brida, calzá `SoporteBanco_V3A` sobre el cuerpo del alojamiento. La placa apoya sobre las orejas del alojamiento y el pie queda hacia el lado del motor.
3. Paso 4: cerrá con 4 tornillos **M4×50**. Atraviesan soporte, alojamiento, orejas del `Stator` y adaptador. Las tuercas van debajo del adaptador.
4. Apretá en cruz y con poca fuerza: las orejas del `Stator` tienen paredes finas.

Después fijá el soporte a la mesa con los 4 M6 o con sargentos.

### Paso 2: actuador de codo con bícep

1. Pasos 1 y 2 de la guía del actuador, igual que en el hombro.
2. Paso 3, punto 6: calzá el extremo de Ø56 del `Bicep_V3A` sobre el cuerpo del alojamiento, con los nervios hacia el lado de la brida.
3. Colocá la brida y sus 4 M4×25.
4. Paso 4: cerrá con 4 tornillos **M4×50**, que atraviesan bícep, alojamiento, `Stator` y adaptador.

Queda un conjunto: bícep con el actuador de codo en una punta.

### Paso 3: bícep al hombro

1. Verificá que la brida del hombro tenga sus 6 tuercas M4 cautivas.
2. Apoyá el extremo de 6 agujeros del bícep sobre la brida del hombro.
3. Atornillá con 6 M4×16 desde la cara de los nervios.
4. Sostené el bícep mientras atornillás: con los motores sin energía el brazo cae por su peso.

### Paso 4: antebrazo al codo

1. Verificá las 6 tuercas cautivas en la brida del codo.
2. Apoyá el disco del `Antebrazo_V3A` sobre la brida, con la placa de la pinza hacia afuera (opuesta al motor).
3. Atornillá con 6 M4×16.

### Paso 5: pinza

1. Meté el pasador 5×10 en el agujero superior de la placa del antebrazo y el `PinzaCentrador_V3A` en el agujero central de Ø20.
2. Meté las 4 tuercas M5 en los alojamientos hexagonales de la cara trasera de la placa.
3. Apoyá `PinzaBase_V3A` sobre la placa: el centrador y el pasador la ubican. Atornillá con los 4 M5×16 desde adentro de la base. **Hacelo antes de poner el servo**, porque el servo tapa dos de esos tornillos.
4. Meté 4 tuercas M3 en las ranuras de las dos paredes transversales de la base.
5. Bajá el servo en la base, con el cable por la muesca de la pared. Las orejas apoyan sobre las paredes. Atornillá con 4 M3×10.
6. Meté 4 tuercas M3 en las ranuras exteriores de las paredes laterales.
7. Apoyá `PinzaGuia_V3A` sobre las paredes laterales. Sus dos nervios inferiores abrazan la tapa del servo.
8. Con el servo energizado y en su posición de "cerrado", calzá el horn redondo en el eje.
9. Apoyá `PinzaPinon_V3A` sobre el horn y pasá el M3×12 por el centro hasta el eje del servo. Antes de apretar del todo, taladrá los agujeros de arrastre usando el horn como plantilla y fijá el piñón al horn con los tornillos que trae el servo.
10. Meté una tuerca M3 en cada alojamiento hexagonal de la cara inferior de las dos `PinzaCremallera_V3A`.
11. Apoyá las dos cremalleras sobre la guía, una a cada lado del piñón, engranadas y con los tacos enfrentados en posición de cerrado.
12. Colocá los dos `PinzaRiel_V3A`: la lengüeta de cada riel entra en la ranura superior de su cremallera.
13. Pasá los 4 tirantes M3×35 por riel, guía y base, hasta las tuercas del punto 6.
14. Atornillá `PinzaDedoA_V3A` y `PinzaDedoB_V3A` a los tacos con 2 M3×16 cada uno. Con la pinza cerrada, las caras de los dedos deben tocarse sobre el eje del antebrazo.

Las cremalleras deben deslizar a mano con el piñón suelto. Si se traban, aflojá un poco los tirantes o repasá la lengüeta del riel.

### Paso 6: tapas de motor

Cada `TapaMotor_V3A` es una funda que abraza el cuerpo del motor. No usa los tornillos del actuador, así que se saca sin desarmar nada.

1. Enchufá el cable del motor.
2. Deslizá la tapa desde atrás, con el cable dentro del corte de la abrazadera. Las 4 muescas del borde dejan pasar las tuercas M4 de las orejas, así que la tapa entra en 4 posiciones.
3. Elegí la posición según hacia dónde sale el cable: en el hombro hacia abajo, en el codo hacia el bícep.
4. Empujá hasta que el borde quede a ras del adaptador y apretá la abrazadera con el M3×20 y su tuerca, apenas lo necesario para que no gire.

La tapa tiene ranuras de ventilación en el costado y en el fondo. Aun así, medí la temperatura del motor en los primeros ensayos: si pasa de 60 °C, bajá la corriente del driver o sacá la tapa.

### Paso 7: canal de cables

Las dos tapas del canal se calzan a presión sobre un nervio: `CanalBicep_V3A` sobre uno de los nervios del bícep y `CanalAntebrazo_V3A` sobre el nervio del antebrazo que tiene la muesca de paso. Forman un conducto de unos 11 × 10 mm junto al nervio.

1. **Cable del servo:** sale por la muesca de la base de la pinza, rodea el borde de la placa del antebrazo y entra por la muesca de la cartela (a 1 cm de la placa, al ras del antebrazo). Sigue junto al nervio hasta el codo.
2. **Cruce del codo:** dejá un bucle libre entre el extremo del canal del antebrazo y el del bícep. Probá el largo moviendo el codo a mano por todo su recorrido antes de fijar nada.
3. **Cable del motor del codo:** el motor está en la cara opuesta a los nervios. Pasá el cable por el borde del bícep, junto al codo, y metelo en el mismo canal que el del servo.
4. Acomodá los dos cables contra el nervio del bícep y calzá `CanalBicep_V3A` encima. Hacé lo mismo con `CanalAntebrazo_V3A`.
5. **Cruce del hombro:** dejá otro bucle libre entre el extremo del canal del bícep y el soporte de banco, y sujetalo al soporte con un precinto.

Si una tapa del canal queda floja, ponele una gota de adhesivo de contacto; si no entra, lijá la cara interior del labio.

### Paso 8: conexiones

1. Cada motor a su TMC2209; los drivers a la fuente de 12 a 24 V.
2. El servo al regulador de 5 a 6 V. Uní las masas del regulador, la fuente y el microcontrolador.

## 4. Primera puesta en marcha

Hacé primero los ensayos de cada actuador por separado, según la guía del actuador. Con el brazo armado:

1. **Sin pinza y sin carga:** mové el hombro y el codo despacio, de a 10°, con la corriente del driver baja.
2. **Límites por software:** el brazo no tiene topes mecánicos. Con el codo plegado 180° la pinza baja por debajo del plano de la mesa, así que hay que limitar los ángulos en el código.
3. **Pinza:** empezá con un rango de pulsos corto y ampliá hasta que las mordazas abran 60 mm (137,5° de giro). No fuerces el servo contra el cierre: en bloqueo consume unos 2,5 A y se calienta.
4. **Carga:** agregá peso de a poco. El hombro está al límite de par con el brazo horizontal.

## 5. Datos del diseño

| Dato | Valor |
|---|---|
| Reducción de cada actuador | 19:1, salida en sentido contrario al motor |
| Distancia hombro a codo | 200 mm |
| Distancia codo a cara de la pinza | 200 mm |
| Largo de la pinza hasta la punta de los dedos | 117,5 mm |
| Apertura de la pinza | 0 a 60 mm |
| Fuerza de cierre por mordaza, servo en bloqueo | 37 N a 4,8 V; 43 N a 6 V |
| Peso estimado de la pinza con servo | unos 175 g |
| Altura del eje del hombro sobre la mesa | 70 mm |

## 6. Pendientes y límites conocidos

- **Par del hombro:** unos 4,9 N·m estimados con el brazo extendido, más cerca de 0,8 N·m que agrega la pinza. Es el límite del diseño en PLA; la carga útil va a ser baja.
- **Motores:** están modelados como NEMA 17 de 40 mm con medidas nominales. Confirmá el largo del cuerpo y del eje antes de imprimir las tapas.
- **Temperatura de los motores:** las tapas reducen la ventilación; por eso van en PETG y con ranuras.
- **Cruces de cable en hombro y codo:** son bucles libres, sin guía; el largo se ajusta a mano.
- **Encoder de salida:** no hay soporte; el ángulo se mide por pasos del motor.
- **Muñeca:** no tiene articulación; la pinza queda fija al antebrazo.
- **Piñón de la pinza:** los agujeros de arrastre no están en el modelo porque dependen del horn.
- **Medidas tomadas de catálogo, a confirmar:** servo MG996R, motor NEMA 17 (cuerpo de 42,3 × 42,3 × 40 mm, eje de 24 mm con plano a 4,5 mm), diámetros de apoyo de los 6806.
- **Interferencias:** verificadas en el modelo con el codo cada 60° y la pinza en 9 aperturas. Las posiciones intermedias del codo se verificaron solo para antebrazo contra bícep, no para la pinza.

## 7. Regenerar los archivos

Desde `STEP/scripts/`, con Python y CadQuery instalados (leen `STEP/fuente/ActuatorV3.STEP`):

```bash
python exportar_piezas_v3a.py      # actuador y sus piezas
python pinza_v3a.py                # pinza y sus piezas
python exportar_brazo_v3a.py       # brazo completo y BOM (incluye tapas y canal)
python exportar_ensamblaje_sw.py   # colocaciones y piezas para la macro
```
