# Cómo llevar el brazo V3A a 6 DOF

Hoy el brazo tiene **2 DOF** (hombro pitch y codo, los dos con actuadores 30E) y una pinza con MG996R. Esta guía explica qué hay que agregar para llegar a 6 DOF, qué actuador va en cada articulación y en qué orden conviene hacerlo.

**Estado:** es una propuesta de diseño. Las piezas nuevas (soporte del hombro, antebrazo con muñeca) **todavía no están modeladas**. Los torques salen de `STEP/scripts/presupuesto_6dof.py`, con masas calculadas desde los STEP y supuestos que hay que confirmar en el banco (ver la sección 8).

## 1. Qué cadena de 6 DOF

Para un humanoide conviene la cadena del brazo humano sin el giro del húmero: **2 ejes en el hombro, 1 en el codo y una muñeca esférica de 3 ejes**.

| # | Articulación | Movimiento | Hoy |
|---|---|---|---|
| J1 | Hombro pitch | Levanta el brazo hacia adelante | **Ya está** (`ActuadorHombro30E_V3A`) |
| J2 | Hombro roll | Levanta el brazo hacia el costado | Nuevo |
| J3 | Codo | Flexiona el codo | **Ya está** (`ActuadorCodo30E_V3A`) |
| J4 | Rotación del antebrazo | Pronación y supinación | Nuevo |
| J5 | Muñeca pitch | Flexiona la muñeca | Nuevo |
| J6 | Giro de la pinza | Rota la pinza sobre su eje | Nuevo |

Dos reglas de geometría que conviene respetar desde el CAD:

- **Los ejes de J1 y J2 se cortan en un punto** (el centro del hombro).
- **Los ejes de J4, J5 y J6 se cortan en un punto** (el centro de la muñeca). Así la muñeca es esférica y la cinemática inversa tiene solución cerrada (criterio de Pieper): la posición de la mano la resuelven J1–J3 y la orientación J4–J6, por separado.

**Alternativa de banco:** cambiar J2 por un **giro de base** (yaw, eje vertical, debajo de J1). Es el esquema de los brazos industriales y es más fácil, porque el yaw no carga gravedad y solo J1 tiene que levantar el brazo. Para un humanoide, el roll del hombro es más fiel. Esta guía sigue la cadena humana. Si preferís la de banco, todo vale igual salvo J2, que pasa a necesitar muy poco torque.

**¿Por qué no 7?** El séptimo eje (giro del húmero) da redundancia: permite mover el codo sin mover la mano. Si más adelante lo querés, va entre J2 y J3. Con un 30E alcanza (ver el presupuesto de 7 DOF en `STEP/scripts/presupuesto_7dof.py`).

## 2. Torque requerido

Brazo extendido y horizontal (peor caso estático), eslabones actuales de 200 mm (hombro–codo y codo–muñeca) y la pinza V3A. El primer número es estático. El segundo suma una aceleración de 180 °/s².

| Articulación | Sin carga | 250 g | 500 g |
|---|---:|---:|---:|
| J1 hombro pitch | 4,1 / 4,5 | 5,5 / **6,1** | 6,8 / **7,7** |
| J2 hombro roll | 3,8 / 4,2 | 5,2 / **5,8** | 6,6 / **7,5** |
| J3 codo | 1,2 / 1,3 | 2,1 / 2,3 | 2,9 / 3,2 |
| J4–J6 muñeca | 0,24 / 0,25 | 0,62 / 0,65 | 1,01 / 1,06 |

Masa móvil (todo lo que cuelga de J1): unos **2,3 kg**. Un actuador 30E completo pesa 691 g; con un NEMA 17 de 60 mm, 911 g.

## 3. Qué actuador va en cada articulación

Capacidad estimada en movimiento, con eficiencia 0,7 del cicloidal y 55 % del par de retención del paso a paso:

| Actuador | En movimiento | Retención |
|---|---:|---:|
| 30E con NEMA 17 de 40 mm (el actual) | 4,6 N·m | 8,4 N·m |
| 30E con NEMA 17 de 60 mm | 7,5 N·m | 13,6 N·m |
| Feetech STS3215 a 12 V (continuo, aprox.) | 0,95 N·m | — |

| Articulación | Propuesta | Margen con 250 g |
|---|---|---|
| J1 hombro pitch | **30E con NEMA 17 de 60 mm** | 7,5 contra 6,1 |
| J2 hombro roll | **30E con NEMA 17 de 60 mm** | 7,5 contra 5,8 |
| J3 codo | **30E actual** (NEMA 17 de 40 mm) | 4,6 contra 2,3 |
| J4, J5, J6 | **Servo de bus Feetech STS3215, versión 12 V** | 0,95 contra 0,65 |
| Pinza | MG996R actual, o un STS3215 para alivianar y tener posición | — |

Conclusiones:

- **El hombro actual no alcanza.** Con la muñeca puesta, J1 necesita 4,5 N·m **sin carga**, justo el límite del 30E con motor de 40 mm. Con 250 g ya no alcanza.
- **El "30E con motor de 60 mm" es casi el mismo actuador.** El NEMA 17 de 60 mm tiene la misma cara (resalte Ø22 y agujeros a 31 mm), así que el adaptador sirve. Cambian la tapa del motor, que tiene que ser más larga, y hay que verificar que el motor más largo no choque con el soporte de banco ni con el soporte del hombro. Hay que confirmar el largo del eje y del plano del modelo que compres.
- **Con 500 g no hay margen en el hombro** (7,7 contra 7,5). Para esa carga hace falta un **resorte de compensación de gravedad** en J1 (y en J2), o un NEMA 23.
- **Los discos de PLA son el límite real del hombro.** A 7,5 N·m el contacto pin–disco ya está cerca de la resistencia del PLA impreso (59–81 MPa a 8,4 N·m). Para J1 y J2, imprimí los discos en **PA o PA-CF**.
- **La muñeca con servos de bus es lo que hace posible el resto.** Un STS3215 pesa unos 55 g y trae encoder de 12 bits y control de posición. Un 30E en la muñeca pesaría 690 g y le sumaría unos 3 N·m al hombro.

## 4. Cambios mecánicos (CAD por hacer)

### 4.1 Soporte del hombro (J1 → J2)

- Una pieza en L que se atornilla a la **brida de J1** (6 × M4 en círculo de Ø50, como el bícep actual) y sostiene el **alojamiento de J2** por las orejas (4 × M4).
- El eje de J2 queda perpendicular al de J1 y lo corta en el centro del hombro.
- La brida de J2 recibe el `Bicep_V3A` sin cambios, porque la interfaz es la misma.
- Hay que dejar lugar al brazo del encoder de J2 y al motor más largo, y que J2 pueda girar unos ±90° sin que el bícep toque el soporte.
- En el camino de carga conviene **PETG-CF, PA-CF o una placa de aluminio**, porque ese soporte lleva todo el brazo en voladizo.

### 4.2 Bícep y codo

Sin cambios: `Bicep_V3A` y `ActuadorCodo30E_V3A` como están.

### 4.3 Antebrazo nuevo con J4

- Reemplaza a `Antebrazo_V3A`. Sale de la brida del codo (misma interfaz de 6 × M4).
- **J4 va cerca del codo**, no en la muñeca, para que su masa quede cerca del eje del codo.
- **El servo no tiene que cargar flexión.** La parte distal del antebrazo gira sobre su propio rodamiento (un 6806 de 30 × 42 × 7 sirve, y deja el centro libre para los cables). El STS3215 solo transmite el giro, con su horn atornillado a la parte que rota.

### 4.4 Muñeca (J5 y J6)

- **J5:** el STS3215 va en una horquilla en U. Del lado opuesto al horn, un rodamiento de apoyo (por ejemplo un 684ZZ o un MR148 sobre un perno) toma la carga radial.
- **J6:** el segundo STS3215 hace girar la pinza. Entre el horn y la pinza va una **placa adaptadora** con la interfaz **ISO 9409-1-31.5-4-M5**, la misma que tiene hoy el antebrazo. Así `Pinza_V3A` se monta sin cambios.
- Los ejes de J4, J5 y J6 se cortan en el mismo punto (sección 1).
- Las medidas del STS3215 (cuerpo, agujeros, horn) hay que sacarlas del plano de Feetech antes de modelar. No están en este repo.

### 4.5 Cables

- Por J1 y J2 pasan los cables de J2, J3 y del bus de la muñeca; por J3, solo el bus de la muñeca y el servo de la pinza.
- Con el bus de servos, a la muñeca le llegan solo **3 hilos** (V+, GND y datos) para J4, J5, J6 y la pinza, si la pinza también es STS3215.
- Dejá un lazo libre en cada articulación que cubra todo el recorrido, como en los canales actuales del bícep y del antebrazo.

## 5. Sensores y electrónica

| Elemento | Cantidad | Nota |
|---|---:|---|
| Driver TMC2209 | 3 | J1, J2 y J3 |
| Encoder de salida **MT6701** por SSI | 3 | Uno por actuador 30E. Comparten reloj y datos; cada uno con su propia línea de selección (CS). Con SSI no existe el problema de direcciones del AS5600 |
| STS3215 versión 12 V | 3 (4 con la pinza) | Cada uno con su ID en el mismo bus |
| Adaptador de bus serie de medio dúplex para los servos | 1 | La placa adaptadora de bus de Feetech, o un circuito con un buffer triestado desde un UART del microcontrolador |
| Fuente de 24 V para los paso a paso | 1 | Dimensionala para 3 motores sosteniendo el brazo: consumen corriente aunque estén quietos |
| Fuente o regulador de 12 V para el bus de servos | 1 | Dimensionala con la corriente de bloqueo de la hoja de datos, por servo |
| Parada de emergencia por hardware | 1 | Que corte la alimentación de los motores, no solo la señal |

Cuando el brazo crezca o se monte en el torso, conviene pasar a **nodos distribuidos sobre CAN**: un microcontrolador por actuador grande, y por las articulaciones solo 4 hilos (24 V, GND, CAN-H y CAN-L).

## 6. Seguridad

- **Sin energía, el brazo se cae.** Un cicloidal de 30:1 no es autoblocante. Hasta tener compensación de gravedad, probá con el brazo apoyado o con un tope.
- **No hay topes mecánicos.** Los límites de cada eje tienen que estar en el firmware, leyendo los encoders, antes de mover nada.
- Arrancá a velocidad baja y sin carga; subí de a poco mientras medís la temperatura de los motores y de las piezas de PLA (cortá a 45 °C).

## 7. Software

- **Modelo del robot:** URDF o MJCF con las masas e inercias reales de cada eslabón. Los ejes de la sección 1 definen las juntas.
- **Cinemática inversa:** cerrada por muñeca esférica (posición con J1–J3, orientación con J4–J6), o numérica (mínimos cuadrados amortiguados, por ejemplo con Pinocchio o ikpy).
- **Singularidades:** aparecen cuando J4 y J6 quedan alineados (muñeca derecha) y cuando el brazo está completamente extendido. Evitalas en la planificación o penalizalas en la recompensa si usás RL.
- **RL:** el mismo flujo que para 2 DOF, con un espacio de acción de 6 (incrementos de posición por articulación).

## 8. Plan por etapas

1. **Validar el 30E en el banco** (lo que viene ahora): juego, torque sin perder pasos, temperatura, lectura del encoder. Con esos datos se corrigen la eficiencia (0,7) y la fracción dinámica (0,55) del presupuesto.
2. **Hombro de 2 ejes:** pasar J1 a motor de 60 mm con discos de PA, diseñar el soporte del hombro y agregar J2 → **3 DOF**.
3. **Muñeca:** antebrazo nuevo con J4, horquilla de J5 y adaptador de J6 → **6 DOF**.
4. **Electrónica:** tres encoders por SSI, bus de servos y parada de emergencia. La migración a CAN, cuando el brazo vaya al torso.
5. **Compensación de gravedad** en J1 y J2 si querés llegar a 500 g de carga.

## 9. Supuestos que hay que confirmar

- **Eficiencia y torque dinámico:** la eficiencia de 0,7 del cicloidal impreso y el 55 % del par de retención en movimiento son supuestos. El ensayo de la etapa 1 los reemplaza.
- **Masas:** las impresas se calcularon con 3 perímetros y 30 % de relleno, y pueden variar ±20 %. Pesá las piezas reales y ajustá `RELLENO` y `PARED` en `presupuesto_7dof.py`.
- **Muñeca y servos:** el soporte de cada servo de la muñeca (30 g), los cables (40 g/m) y las distancias de la muñeca vienen del presupuesto de 7 DOF, no de un diseño.
- **STS3215:** el par continuo de 0,95 N·m a 12 V es aproximadamente un tercio del de bloqueo. Confirmalo con la hoja de datos de la versión que compres.
- **Pose:** solo se evaluó la peor pose estática con una aceleración fija. No incluye impactos.

Todos los largos, masas y cargas se editan al principio de `STEP/scripts/presupuesto_6dof.py` y `STEP/scripts/presupuesto_7dof.py`.
