# Actuador V3A 30M: encoder en la cola del motor

Reemplaza al 30E. El reductor es el mismo (30:1, pines de salida de acero, anillo inferior), pero el encoder ya no va al costado con un engranaje: va **en el eje, detrás del motor**, dentro de la tapa del motor. Nada sobresale al costado del actuador. Lo único que cambia por fuera es que la tapa del motor es 22 mm más larga.

Dos versiones con las mismas piezas: `ActuadorHombro30M_V3A` (sobre el soporte de banco) y `ActuadorCodo30M_V3A` (sobre el bícep). Cada una tiene además una variante sin encoder con el mismo reductor. Solo cambian los 4 tornillos de las orejas (placa de 6 u 8 mm) y hacia dónde mira la abrazadera de la tapa (la salida del cable), igual que en el brazo V3A.

**Estado:** sin interferencias en el modelo; todavía no se imprimió ni se ensayó.

## Cómo mide

```
   brida ─ salida (gira 1 vuelta)          ← imán Ø3 del cero en la brida
   ───────── alojamiento ─────────          ← Hall A3144 en la cara superior
   reductor 30:1
   motor NEMA 17 de doble eje
      eje trasero ── buje con imán Ø8 diametral
                     1 mm de aire
                     placa MT6701 (en la tapa)
```

1. **MT6701 en el eje del motor:** lee el ángulo del motor con 14 bits. La salida gira 30 veces menos, así que en la salida cada cuenta vale 360 / (16384 × 30) = **0,0007°**.
2. **Vueltas del motor:** el firmware lleva la cuenta de las vueltas (desenrollando la lectura). Ángulo de salida = −(vueltas × 360 + lectura − cero) / 30. El signo menos es porque el cicloidal invierte el giro; confirmá el signo en la calibración, porque también depende de que la placa mira al imán desde atrás.
3. **Sensor de cero (Hall):** el MT6701 es absoluto solo dentro de una vuelta del motor, o sea 12° de salida. Para saber en cuál de esas 30 vueltas está la salida al encender, un Hall en el alojamiento detecta el imán de la brida una vez por vuelta de salida, en la pose de referencia del modelo.

**Lo que no mide:** el juego del reductor y la deformación de los discos, porque el encoder está antes del reductor. En el 30E el engranaje lateral sumaba ±0,24° de juego propio; acá ese error no existe, pero el juego del cicloidal tampoco se ve.

## Piezas

### Impresas (por actuador)

| Pieza | Cant. | Material | Orientación | Nota |
|---|---:|---|---|---|
| `Stator30E_V3A` | 1 | PLA | Base sobre la cama | Igual que el 30E |
| `CycloidalGear30_V3A` | 2 | PLA (PA para cargas altas) | Plano | Igual que el 30E |
| `ShaftCam30_V3A` | 1 | PLA | Vertical | Igual que el 30E |
| `OutputCarrier30E_V3A` | 1 | PLA | Plato sobre la cama | Taladrar a 4,0 los 6 agujeros |
| `AnilloPines30E_V3A` | 1 | PLA | Plano | Taladrar a 4,0 los 6 agujeros |
| `BearingSpacer_V3A` | 1 | PLA | Plano | |
| `MotorAdapter_V3A` | 1 | PETG o ABS | Plano | |
| `BearingHousing30M_V3A` | 1 | PLA | Base sobre la cama | **Sin soportes** (el 30E los necesitaba). Bolsillo del Hall arriba |
| `OutputFlange30M_V3A` | 1 | PLA | Cara superior sobre la cama | Bolsillo del imán del cero en la cara de abajo |
| `TapaMotorEncoder_V3A` | 1 | **PETG** | Fondo sobre la cama | Sin soportes: el tope interior es un chaflán a 45° |
| `PortaImanMotor_V3A` | 1 | **PETG** | Alojamiento del imán sobre la cama | Está pegado al eje del motor, que calienta |

Herramientas (una sola para todos los actuadores):

| Pieza | Para qué |
|---|---|
| `GalgaIman_V3A` | Deja la cara del imán a 21,0 mm de la cara trasera del motor mientras se seca el pegamento |
| `CentradorChip_V3A` | Centra el chip de la placa sobre el eje (el MT6701 admite 0,3 mm de desalineación como máximo) |

Ya no se imprimen `EngranajeSensor_V3A`, `PortaIman_V3A`, `SoporteSensor_V3A`, `BearingHousing30E_V3A` ni `OutputFlange30E_V3A`, y la `TapaMotor_V3A` del brazo se reemplaza por la `TapaMotorEncoder_V3A`.

### A comprar (por actuador)

| Componente | Cant. | Nota |
|---|---:|---|
| **Motor NEMA 17 de 40 mm de doble eje** (17HS4401 doble eje o equivalente) | 1 | Eje trasero Ø5 de **7,5 a 17,5 mm**; el modelo usa 13. Resalte trasero de hasta 2 mm de alto y Ø22. Medí el tuyo antes de imprimir |
| Placa **MT6701** de hasta 24 × 24 mm | 1 | Leela por SSI. El chip tiene que estar del lado que mira al imán |
| Imán de neodimio **Ø8 × 2,5 diametral** | 1 | El que recomienda MagnTek para el MT6701 |
| Sensor Hall **A3144** (encapsulado UA, TO-92 plano) o equivalente unipolar | 1 | Salida de colector abierto: pull-up de 10 kΩ a 3,3 V |
| Imán de neodimio **Ø3 × 2 axial** | 1 | Con el **sur** hacia el Hall (el A3144 conmuta con polo sur) |
| Tornillo ISO 4762 M3 × 20 y tuerca M3 | 1 + 1 | Abrazadera de la tapa |
| Pasadores ISO 8734 4 m6 × 24 | 37 | Igual que el 30E |
| 6806-2RS, 6000-2RS, MR148 | 2, 2, 1 | Igual que el 30E |
| M4 × 50, M4 × 25, tuercas M4, M3 × 8 avellanado | 4, 4, 14, 4 | Igual que el 30E |

Ya no hacen falta: 684ZZ, pasador 4 × 16 inoxidable, imán Ø6 ni los M3 × 10 de la bandeja.

Las listas completas están en el `BOM.csv` y el `LEEME.md` de cada carpeta (sección Archivos).

## Archivos

Todo está en `STEP/actuadores/`, una carpeta por articulación y por variante ([índice](../STEP/actuadores/README.md)):

| Carpeta | Actuador |
|---|---|
| `Hombro/ConEncoder` | `ActuadorHombro30M_V3A` |
| `Hombro/SinEncoder` | `ActuadorHombro30_V3A`: mismo reductor, con `BearingHousing_V3A`, `OutputFlange_V3A`, `TapaMotor_V3A` y motor de un eje |
| `Codo/ConEncoder` | `ActuadorCodo30M_V3A` |
| `Codo/SinEncoder` | `ActuadorCodo30_V3A` |

Cada una tiene el actuador armado en un STEP, `piezas/`, `BOM.csv`, `LEEME.md` (qué imprimir y comprar) y la macro `ArmarActuador.bas` con su `ensamblaje_sw/colocaciones.csv`. Las genera `STEP/scripts/actuator_v3a30m.py`:

```bash
python STEP/scripts/actuator_v3a30m.py    # lee STEP/fuente/ActuatorV3.STEP
```

Tarda unos 10 minutos. Antes tienen que existir los `piezas/*.STEP` del V3A y del 30:1.

**SolidWorks:** en la carpeta del actuador que quieras, guardá una macro nueva como `ArmarActuador.swp`, importá `ArmarActuador.bas`, borrá el módulo vacío y ejecutá `main`. Arma `ensamblaje_sw/<Actuador>.SLDASM`.

## Armado (diferencias con el 30E)

1. **Reductor y salida:** igual que el 30E, con `BearingHousing30M_V3A` y `OutputFlange30M_V3A`.
2. **Imán del cero:** pegá el imán Ø3 × 2 en el bolsillo de la cara inferior de la brida, con el sur hacia abajo. Para saber cuál es el sur, acercale el Hall alimentado: la salida baja cuando lo ve.
3. **Hall:** apoyalo en su bolsillo de la cara superior del alojamiento, con la **cara marcada hacia arriba**. Doblá las patas hacia afuera por la ranura y después hacia abajo por la canaleta exterior. Soldá los cables en la punta de las patas, por encima de la placa del soporte o del bícep, y aislá cada soldadura. Fijalo con una gota de epoxi.
4. **Imán del motor:**
   1. Pegá el imán Ø8 en el `PortaImanMotor_V3A`.
   2. Poné pegamento en el agujero del buje (retenedor tipo Loctite 638 o epoxi) y calzalo en el eje trasero.
   3. Apoyá la `GalgaIman_V3A` sobre la cara trasera del motor, con el buje dentro, y empujá el buje hasta que el imán toque el fondo de la galga.
   4. Esperá a que cure y sacá la galga.
5. **Placa MT6701:**
   1. Poné unos puntos de epoxi en el escalón del vaso de la tapa.
   2. Apoyá la placa, con el chip hacia arriba (hacia el motor) y el cable hacia la ranura de la abrazadera.
   3. Meté el `CentradorChip_V3A` por el tope de la tapa: la ventana tiene que tragarse el chip. Si no entra, girá el centrador y mové la placa hasta que entre.
   4. Esperá a que cure el epoxi y sacá el centrador.
6. **Tapa:** calzala sobre el motor hasta que el tope interior apoye en la cara trasera del motor y apretá la abrazadera con el M3 × 20. Así la distancia del chip al imán queda referida al motor y no a su largo.

## Firmware

- **Lectura:** SSI del MT6701 (CSN, CLK y DO; período de reloj mínimo de 64 ns según la hoja de datos). Con varios actuadores, CLK y DO se comparten y cada sensor tiene su CSN. Leé a 1 kHz o más: para no perder vueltas, entre dos lecturas el motor tiene que girar menos de media vuelta. A 1 kHz eso deja hasta 30 000 rpm de motor; el límite real lo pone el motor.
- **Arranque:**
  1. Leé el MT6701.
  2. Mové la articulación despacio hacia la pose de referencia hasta que el Hall cambie de estado. El sentido lo sabés si guardaste el último ángulo en la memoria no volátil.
  3. En ese flanco, guardá la lectura del motor como cero de la salida. Desde ahí el ángulo es absoluto.
- **Siempre en el mismo sentido:** tomá el flanco del Hall acercándote siempre desde el mismo lado, así el ancho de la zona del Hall no cambia el cero.
- **Pasos perdidos:** compará la posición que mandaste con la leída; si difieren más de un umbral, detené el motor. Con TMC2209 se sigue usando STEP/DIR.

## Verificaciones del modelo

Todas salen de `STEP/scripts/actuator_v3a30m.py`, en las dos versiones:

| Verificación | Resultado |
|---|---|
| Interferencias 3D en la pose de referencia (incluye motor, tapa, buje, imanes y Hall) | Ninguna |
| Salida girada 17°, 120° y 233°, con la leva, los discos y el eje del motor girados | Ninguna |
| Reductor con la leva en otras tres posiciones | Ninguna |
| Hombro: soporte de banco fijo y bícep con su canal girando una vuelta de a 15° | Sin choque |
| Codo: bícep y canal fijos, antebrazo con su canal girando una vuelta de a 15° | Sin choque |

Pila del encoder (z del actuador, cara del motor en −8):

| Elemento | z (mm) |
|---|---:|
| Cara trasera del motor | −48,00 |
| Punta del eje trasero (13 mm nominal) | −61,00 |
| Cara superior del buje | −50,50 |
| Cara del imán | −69,00 |
| Cara del chip (SOP-8 de 1,75) | −70,00 |
| Cara de la placa | −71,75 |
| Fondo de la tapa | −77,85 |

| Caso | Entrehierro |
|---|---:|
| SOP-8 de 1,75 mm y placa de 1,6 mm (diseño) | 1,00 mm |
| SOP-8 de 1,45 mm | 1,30 mm |
| Placa de 0,8 mm | 1,80 mm |
| Máximo del MT6701 | 2,0 mm |

Imán del cero: queda a 1 mm del Hall más unos 0,5 mm hasta el elemento sensible. Con un N35 (Br ≈ 1,2 T) el campo en el Hall da unos **1270 G** (fórmula de cilindro axial sobre su eje). Es bastante más que el punto de operación de un A3144, pero confirmalo con la hoja de datos del que compres, porque hay muchos clones.

## Comparación con el 30E

| | 30E (engranaje lateral) | 30M (cola del motor) |
|---|---|---|
| Qué mide | La salida, directa | El motor; salida = motor / 30 |
| Absoluto al encender | Sí | Dentro de 12°; necesita el Hall y un movimiento corto |
| Resolución en la salida | 0,022° (14 bits) | 0,0007° |
| Juego propio del encoder | ±0,24° (engrane) | Ninguno |
| Ve el juego del reductor | Sí | No |
| Lo que sobresale | Brazo lateral hasta 70 mm del eje | Nada al costado; tapa 22 mm más larga |
| Piezas de encoder | 8 impresas o compradas + 2 rodamientos | 4 + 2 herramientas |

## Límites conocidos

- **Eje trasero sin plano confirmado:** el largo de 13 mm sale de un modelo de terceros del 17HS4401 de doble eje ([Cults3D](https://cults3d.com/en/3d-model/tool/nema-17-dual-shaft-stepper-motor-17hs4401d-high-precision-cad)), no de un plano del fabricante. El buje admite de 7,5 a 17,5 mm. Si el tuyo es más largo, cortalo.
- **Cara trasera del motor:** el diseño supone un resalte de hasta 2 mm y Ø22, y que no hay nada entre r 12 y r 19 donde apoyan la tapa y la galga. Si tu motor tiene cabezas de tornillo ahí, avisá.
- **Placa del MT6701 sin modelar:** no hay un plano confiable de los módulos comerciales. Por eso la placa se centra con el centrador sobre el chip y se pega. El centrado depende de que la tapa calce bien en el motor; si la lectura sale con ondulación, calibrá en firmware con una tabla de corrección.
- **Juego del reductor:** no se mide. Si para RL necesitás el ángulo real de la salida, agregá el encoder de salida del 30E o mide el juego en el banco y modelalo.
- **El brazo armado (`Brazo_V3A`) todavía usa los actuadores 19:1.**

## Fuentes

- MagnTek, *MT6701 Hall Based Angle Position Encoder Sensor*, Rev 0.1 (2020), secciones 5 (entrada magnética) y 8.1 (SOP-8) ([copia](https://voltiq.ru/datasheets/MT6701.pdf)).
- Allegro MicroSystems, hojas de datos A3141–A3144, encapsulado UA ([copia](https://cdn.shopify.com/s/files/1/1560/1473/files/a3144eul.pdf)).
- Largo del eje trasero: modelo de terceros, sin confirmar ([Cults3D](https://cults3d.com/en/3d-model/tool/nema-17-dual-shaft-stepper-motor-17hs4401d-high-precision-cad)).
