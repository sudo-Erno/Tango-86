Guía de trabajo para probar V3 y diseñar el brazo del humanoide. Actualizada el 13 de noviembre de 2026.

La recomendación es **caracterizar el prototipo que ya imprimiste y diseñar en paralelo el esquema del brazo**, dejando las piezas definitivas condicionadas a las mediciones. Podés avanzar ahora: el primer objetivo físico será una articulación instrumentada; después, hombro y codo sobre un soporte fijo. El alcance final del proyecto sigue incluyendo locomoción, manipulación e interacción.

Los datos que confirmaste son: reductora **20:1**, motor **NEMA 17 provisional**, piezas impresas en **PLA**, acceso a impresión 3D, mecanizado y algo de electrónica. Querés un humanoide más alto que Asimov y cargas livianas, pero todavía no definiste altura ni carga por mano. Los números de ejemplo de este documento son supuestos para aprender a dimensionar; no fijan esas especificaciones.

**La revisión de V3 se basa en las tres imágenes de Notion y su lista de componentes.** Pude ver vistas exteriores y un despiece con dos discos de perfil cicloidal, carcasa, eje excéntrico aparente y un elemento con pasadores. La lista indica dos rodamientos de 14 × 8 × 4 mm, dos de 26 × 10 × 8 mm y cuatro tornillos M4 con longitudes por definir. No tuve acceso al ensamblaje nativo, cotas, ajustes ni materiales asignados en SolidWorks; las imágenes no permiten certificar resistencia, relación exacta ni capacidad de carga. Tampoco muestran el conjunto completo motor–controlador–sensores. [Tu página Actuators, apartado V3](https://app.notion.com/p/Actuators-2e83ead24cfe80faa232f00636060064).

En términos funcionales, la reductora transforma torque y velocidad. El actuador completo también necesita motor, controlador, medición de posición y una interfaz estructural con el brazo. El NEMA 17 actual sirve como punto de partida experimental; su aptitud para hombro o codo queda pendiente de medir el conjunto.

**Primero, cerrá la ficha del prototipo.** Registrá estos datos antes de aplicar carga:

| Dato | Estado actual | Acción |
| --- | --- | --- |
| Motor y corriente nominal por fase | NEMA 17; modelo pendiente | Anotar etiqueta y conseguir ficha técnica |
| Driver y alimentación | Pendientes | Anotar modelo, tensión, ajuste de corriente y modo de micropasos |
| Reducción | 20:1 declarada | Verificar giro y sentido reales |
| Material | PLA | Registrar marca, orientación, capas, perímetros, relleno y piezas metálicas |
| Masa y dimensiones exteriores | Pendientes | Pesar y medir el conjunto completo |
| Posición medida en salida | No informada | Prever encoder o instrumento externo de medición |
| Rodamientos y fijaciones | Lista parcial en Notion | Confirmar códigos, dimensiones reales, material y retenciones |
| Torque, velocidad y ciclo de trabajo admisibles | Sin ensayar | Determinar progresivamente en banco |

NEMA 17 describe el tamaño de montaje; no especifica un torque único. Además, el torque de retención de un paso a paso se refiere a una condición estacionaria energizada. Para mover el brazo necesitás la curva torque–velocidad del motor con su driver y alimentación. La reducción automática de corriente en reposo también puede disminuir la capacidad de sostener una postura. [Tamaños de motor](https://www.orientalmotor.com/stepper-motors/stepper-motor-frame-sizes.html), [lectura de especificaciones de un paso a paso](https://www.orientalmotor.com.sg/sg/products/stepping-motors/spec-guide).

Con 20:1, la relación ideal de velocidades es `n_salida = n_motor / 20`. Durante movimiento, una primera aproximación del torque es `T_salida ≈ 20 × η × T_motor`, donde η es la eficiencia real. No conocemos η de tu reductora, y tampoco su límite estructural. Multiplicar el torque de catálogo por 20 no establece la capacidad continua del conjunto. [Relaciones de transmisión y selección de reductoras, maxon](https://www.maxongroup.com/assets/public/caas/v1/media/56986/data/32bb5bfabd9ce7d852292f275410c997/knowledge-support-support-antriebswissen-kurz-erklaert-gear-download.pdf).

| Velocidad de salida que quieras evaluar | Velocidad necesaria del motor con 20:1 |
| --- | ---: |
| 1 rpm, equivalente a 6°/s | 20 rpm |
| 5 rpm, equivalente a 30°/s | 100 rpm |
| 10 rpm, equivalente a 60°/s | 200 rpm |
| 30 rpm, equivalente a 180°/s | 600 rpm |

Esta tabla es una conversión cinemática, no una afirmación de que el NEMA disponible alcance todos esos puntos con carga. Si el motor fuera de 1,8° por paso completo, la salida tendría 0,09° por paso completo y 0,005625° por micropaso a 1/16. Verificá el ángulo real del motor. Esa resolución de comando no equivale a precisión mecánica: intervienen micropasos, elasticidad, holgura y pérdidas de sincronismo. [Nota técnica de Texas Instruments sobre micropasos y precisión](https://www.ti.com/jp/lit/an/sloa293a/sloa293a.pdf).

**Antes de encender, revisá estas interfaces de V3 en SolidWorks y en la pieza impresa.** Son verificaciones propuestas, no fallas confirmadas:

| Interfaz | Qué comprobar | Por qué importa |
| --- | --- | --- |
| Discos y excéntricas | Posición relativa, fase prevista, holguras y giro completo | Dos discos no garantizan por sí solos una distribución correcta de carga |
| Pasadores | Diámetro, rectitud, retención y superficie de contacto | Una rosca trabajando como pista desgasta y añade juego |
| Rodamientos | Código, dimensiones, asientos, retención axial y alineación | Un ajuste forzado puede deformar el alojamiento o trabar el conjunto |
| Salida hacia el brazo | Qué pieza entrega torque y cómo se fija el eslabón | Hay que distinguir salida giratoria, entrada y carcasa fija |
| Soporte del eslabón | Rodamientos y distancia entre apoyos | El brazo transmite fuerza y momento flector, además de torque |
| Tornillos y orejas | Longitud efectiva, apoyo, acceso y deformación del PLA | Las orejas de cierre no quedan calificadas automáticamente como fijación del brazo |
| Motor y carcasa | Alineación, acoplamiento y camino térmico | El calentamiento del motor puede afectar piezas impresas |

Normalizá las dimensiones de rodamientos como **diámetro interior d × exterior D × ancho B**. Si tu anotación de Notion usa exterior × interior × ancho, 26 × 10 × 8 pasa a 10 × 26 × 8 mm. Esa medida corresponde a la serie 6000; 6001 corresponde a 12 × 28 × 8 mm. Los pequeños de 8 × 14 × 4 mm son compatibles dimensionalmente con variantes MR148ZZ/MR148-2RS; confirmá la pieza concreta porque la versión abierta MR148 puede tener otro ancho. Las dimensiones no bastan para validar capacidad de carga. [Catálogo NSK](https://www.nsk.com/content/dam/nsk/am/en_us/documents/bearings-americas/Bearing-and-Linear-Replacement-Guide.pdf), [tabla dimensional de SMB](https://www.smbbearings.com/products/miniature-bearings.html).

Para el primer codo, mi propuesta es que una horquilla y apoyos estructurales transmitan la flexión del brazo al soporte, mientras la reductora transmite principalmente el torque. Si tu salida actual ya está diseñada para ambas funciones, calculala y ensayala como tal. No supongas que un rodamiento pequeño sobre el eje central puede sostener todo el brazo en voladizo.

**El PLA actual es útil para aprender sobre el mecanismo.** En particular, permite identificar interferencias, problemas de montaje, ruido, fricción y juego. Su capacidad para una articulación definitiva requiere evaluar temperatura, carga sostenida, desgaste y orientación de impresión. Prusa lo presenta como un material útil para prototipos que no exigen alta resistencia térmica o mecánica. Esto no determina un límite para tu pieza específica. [Guía de PLA de Prusa](https://help.prusa3d.com/article/pla_2062).

Registrá la temperatura cerca del motor, los alojamientos y la carcasa. No uses la temperatura de fusión del filamento como límite de servicio. Definí límites conservadores a partir de la ficha del PLA y de los componentes; si no tenés esos datos, limitá la etapa a verificaciones cortas de baja carga. Un cambio a PETG, nylon o metal exigiría revisar dimensiones, rigidez y ajustes; no corrige automáticamente un mal camino de cargas.

**El banco debe medir torque y movimiento sin depender del conteo de pasos.** Fijá la carcasa sobre una base rígida, instalá una palanca corta en la salida y medí su longitud desde el eje hasta la línea de aplicación de fuerza. Usá una balanza de resorte o celda de carga para aplicar fuerza perpendicular de forma controlada. Si usás masas suspendidas, agregá una retención independiente para limitar su caída y contabilizá la masa de la propia palanca.

```mermaid
flowchart LR
    A[Base rígida] --> B[Carcasa fija de V3]
    C[NEMA 17 y driver] --> B
    B --> D[Salida y palanca de longitud conocida]
    D --> E[Fuerza medida perpendicular]
    F[Encoder o medición angular externa] --> D
    G[Registro de temperatura y alimentación] --> B
```

Prepará fuente y protección compatibles con el driver, medios para deshabilitarlo y cortar alimentación, sensores de temperatura y registro de ángulos. El ajuste de corriente debe respetar las especificaciones del motor y la convención del driver —pico o RMS—. No deduzcas corriente de fase de la corriente indicada por la fuente. Sostené la carga antes de deshabilitar el motor: una reducción 20:1 no garantiza autobloqueo.

La secuencia propuesta es:

1. **Inspección y giro sin energía.** Revisar ajustes y retenciones. Girar la entrada lentamente durante suficientes vueltas para recorrer una vuelta completa de salida. Buscar roces, puntos duros y flexión de tapas. Resolverlos antes de energizar.
2. **Movimiento sin carga.** Empezar con corriente limitada dentro de la ficha, baja velocidad y rampas suaves. Verificar sentido y reducción: aproximadamente 20 vueltas reales de entrada por una de salida, si la relación declarada se confirma. Medir la salida; los pulsos enviados no prueban que el motor giró lo indicado.
3. **Posicionamiento.** Comandar desplazamientos pequeños y retornos al mismo punto, desde ambos sentidos. Registrar error máximo y dispersión durante al menos 10 repeticiones iniciales. Repetir en diferentes posiciones del ciclo.
4. **Holgura y elasticidad.** Con la entrada inmovilizada mediante un método seguro, aplicar fuerzas pequeñas de signo contrario en salida y registrar torque y ángulo. Separar movimiento perdido al invertir, deformación bajo carga y movimiento del soporte. No interpretar toda la variación como backlash.
5. **Carga progresiva.** Una vez revisado el límite mecánico preliminar, aumentar torque en escalones pequeños. En cada escalón registrar velocidad, ángulo real, error, temperatura, corriente/configuración y ruidos. No buscar el máximo provocando bloqueo o rotura.
6. **Trabajo repetido y temperatura.** Reproducir el ciclo que necesitará el brazo: mover, sostener y regresar. Los primeros ensayos de 5–10 minutos solo detectan problemas tempranos; una clasificación continua requiere un ensayo más largo, estabilización térmica y ausencia de deriva y daño.
7. **Inspección posterior.** Descargar, desenergizar e inspeccionar discos, pasadores, rodamientos, tornillos y asientos. Volver a medir juego y repetir una prueba de referencia. Comparar con el estado inicial.

Detené el ensayo ante pasos perdidos, movimiento inesperado, desprendimiento de capas, desplazamiento de asientos, aflojamiento, ruido nuevo o al alcanzar cualquiera de los límites definidos. Estos resultados sirven para localizar una limitación; no son un motivo para aumentar corriente sin revisar la causa.

Para una fuerza perpendicular, `T = F × r`. Con una masa suspendida y palanca horizontal, `T = m × 9,81 × r`. Una masa de 0,5 kg a 0,10 m produce aproximadamente **0,49 N·m**; a 0,30 m produce **1,47 N·m**. Son ejemplos de conversión, no cargas autorizadas para V3. Con la palanca inclinada cambia la distancia perpendicular a la gravedad.

La salida de las pruebas debe ser una **envolvente de operación**, no un único torque máximo:

| Condición | Qué hay que obtener |
| --- | --- |
| Sin carga | Velocidad real, regularidad, temperatura y repetibilidad |
| Carga y velocidad definidas | Torque sostenido, error de posición y ausencia de pasos perdidos |
| Postura sostenida | Duración, configuración de corriente en reposo y deriva térmica/mecánica |
| Inversión | Juego, histéresis y elasticidad a torque de ensayo conocido |
| Ciclos repetidos | Desgaste, aflojamiento y cambio de prestaciones |

Por ahora, no estimaría torque de salida a partir de corriente en tu NEMA 17. En un paso a paso en lazo abierto, la corriente configurada no revela de forma única el torque real ni confirma posición. Medí la carga externamente. Para medir eficiencia mecánica durante movimiento necesitarías torque y velocidad de entrada y salida; `P_mecánica_salida / P_eléctrica_entrada` mide otra eficiencia, que incluye motor y electrónica. En reposo no se determina eficiencia por una relación de potencias mecánicas nulas.

**Mientras probás V3, diseñá el brazo desde las tareas y las masas.** Un humanoide más alto no obliga a copiar las proporciones humanas ni a alargar cada eslabón. Definí primero qué objetos debe alcanzar, dónde están y qué orientación necesita la pinza. Para un robot más alto que la referencia Asimov de aproximadamente 1,2 m, mantené altura total, altura del hombro y alcance como parámetros separados. [Referencia Asimov](https://docs.menlo.ai/asimov/1/overview).

Si se ampliara todo geométricamente con el mismo material, la masa crecería con el cubo de la escala y el torque gravitatorio de peso propio aproximadamente con la cuarta potencia. Pasar de 1,2 a 1,5 m daría un factor de torque de aproximadamente 2,44 bajo ese supuesto. Es una deducción dimensional, no una predicción de tu robot: una estructura liviana diseñada de nuevo puede cambiar mucho ese resultado. Para un objeto de masa fija, su torque crece con el brazo de palanca.

Mi propuesta de arquitectura es:

| Etapa | Articulaciones | Propósito |
| --- | --- | --- |
| Primer módulo | Codo de un eje | Validar reductora, apoyo estructural, encoder y control |
| Primer brazo físico | Hombro adelante/atrás y codo | Evaluar alcance y cargas en un plano vertical |
| Brazo básico espacial | Tres ejes de hombro y un codo: 4 DOF | Colocar la mano en el espacio con orientación limitada |
| Ampliación | Rotación del antebrazo y dos ejes de muñeca: hasta 7 DOF | Ganar orientación y flexibilidad según la tarea |
| Agarre | Pinza simple con actuador propio | Manipular objetos livianos conocidos |

Diseñá interfaces para ampliar, pero construí primero los dos ejes principales. Una pinza simple reduce masa y complejidad distal. Cada motor que agregues cerca de la mano aumenta la exigencia del codo y del hombro. No hace falta que todas las articulaciones usen el mismo actuador: el hombro suele necesitar una solución diferente de la muñeca.

Para dimensionar gravedad, calculá en cada articulación la suma `T_gravedad = Σ(m_j × g × d_j)`, usando la distancia perpendicular desde ese eje a la línea de gravedad de cada masa situada aguas abajo. Incluí eslabones, reductoras, motores, pinza, cables y objeto. Para fuerzas externas se usa la relación con el Jacobiano; para movimiento se añaden inercia y otros términos. [Estática de cadenas, Modern Robotics](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-2-statics-of-open-chains/), [dinámica inversa](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-3-newton-euler-inverse-dynamics/).

El siguiente ejemplo supone un brazo horizontal, ejes de hombro y codo paralelos, longitud hombro–codo de 0,30 m, codo–muñeca de 0,25 m y objeto a 0,65 m del hombro. Las masas son inventadas para el cálculo; no describen V3 ni el brazo que construirás. Se omiten masas proximales coincidentes con el eje del hombro y las articulaciones aún no añadidas.

| Componente | Masa supuesta | Distancia horizontal al hombro | Distancia horizontal al codo |
| --- | ---: | ---: | ---: |
| Eslabón superior | 0,60 kg | 0,150 m | No está aguas abajo |
| Actuador del codo | 0,35 kg | 0,300 m | 0 m, idealizado |
| Antebrazo | 0,45 kg | 0,425 m | 0,125 m |
| Actuador de muñeca | 0,20 kg | 0,550 m | 0,250 m |
| Pinza | 0,25 kg | 0,600 m | 0,300 m |
| Objeto | Variable | 0,650 m | 0,350 m |

Los resultados estáticos son:

| Masa del objeto | Torque de hombro | Torque de codo |
| --- | ---: | ---: |
| 0 kg | 6,34 N·m | 1,78 N·m |
| 0,5 kg | 9,53 N·m | 3,49 N·m |
| 1,0 kg | 12,72 N·m | 5,21 N·m |

En este ejemplo, sostener 0,5 kg exige al hombro bastante más que el torque del objeto aislado. Si V3 midiera una capacidad sostenida menor, las opciones serían reducir alcance o masa distal, cambiar motor/transmisión, limitar tareas o añadir compensación de gravedad. Una compensación con resortes requiere su propio cálculo y no elimina las cargas estructurales.

Después agregá la trayectoria: velocidad y aceleración, inercia del motor reflejada por la transmisión, fricción y cargas externas. La reducción también aumenta la inercia del rotor vista desde la articulación aproximadamente con el cuadrado de su relación, bajo un modelo ideal rígido. Elegí margen de diseño después de identificar incertidumbres; un factor arbitrario aplicado al torque estático no reemplaza la dinámica ni el ensayo térmico. [Actuación, transmisión y fricción](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-9-actuation-gearing-and-friction/).

El juego también se convierte en error de mano. Como aproximación para una articulación, `error_lineal ≈ alcance × error_angular_en_radianes`. A 0,65 m, 0,5° equivale a unos **5,7 mm**, antes de sumar los demás ejes y la flexión. Definí precisión desde la tarea de agarre y usala para fijar metas de juego, rigidez, sensores y control; no fijes una tolerancia solo porque el driver admite muchos micropasos.

**En SolidWorks, trabajá primero con un ensamblaje simplificado y paramétrico.** La secuencia propuesta es:

1. Crear un esqueleto con centros articulares, ejes, longitud superior, antebrazo y desplazamiento hasta la pinza. Dejar altura del hombro y carga como variables.
2. Crear volúmenes simples de eslabones y actuadores. Definir zonas para cables, conectores, rodamientos y tornillos antes de modelar carcasas.
3. Asignar materiales y masas creíbles. Para impresión con relleno, contrastar la masa CAD con la estimada por el laminador y después con una balanza; no asumir que una pieza maciza modelada representa la impresa.
4. Obtener masa, centro de masa e inercia de cada conjunto móvil y expresarlos respecto de marcos documentados. SolidWorks permite consultar y ajustar propiedades de masa. [Ayuda oficial](https://help.solidworks.com/2022/English/SolidWorks/sldworks/HIDD_MASSPROPERTY_TEXT_DLG.htm).
5. Modelar articulaciones con límites y revisar interferencias en todo el recorrido, especialmente hombro–torso y codo plegado. Prever topes y margen para cables.
6. Evaluar al menos brazo horizontal, codo flexionado, brazo lateral y posición baja, con y sin objeto. Calcular torque y reacciones estructurales.
7. Si tu licencia tiene Motion Analysis, añadir gravedad, masas, contactos/relaciones adecuados y trayectorias suaves; extraer torque requerido del motor de la simulación. Una animación visual no valida ese torque. [Resultados de torque en Motion Analysis](https://help.solidworks.com/2024/english/SolidWorks/motionstudies/t_plotting_torques.htm).
8. Revisar deformación y esfuerzos en soportes, ejes, pasadores y fijaciones. En piezas impresas, un material isotrópico genérico no demuestra resistencia entre capas; validar con piezas de prueba y cargas representativas.
9. Fabricar el módulo del codo y después el conjunto de dos ejes. Actualizar el modelo con las masas y rigideces medidas antes de completar el brazo.

El montaje del brazo en banco necesita una base que soporte el momento completo sin volcar. Más adelante, el mismo movimiento trasladará el centro de masa y generará reacciones en el torso del humanoide. Eso requerirá validar equilibrio y, si cambia tamaño o distribución de masas respecto de Asimov, adaptar el modelo y el controlador de locomoción. Una política de marcha no se transfiere automáticamente a un robot ampliado.

**La decisión sobre el motor puede esperar a los primeros resultados.** Conservá el NEMA 17 para aprender si la reductora gira correctamente y para ensayos de baja carga. Luego compará requisitos de la articulación con puntos medidos de torque, velocidad y duración. Un paso a paso con encoder puede resolver algunas tareas lentas; un servo o BLDC con encoder y control adecuado puede resultar más conveniente si necesitás velocidad, menor masa o interacción controlada. El cambio se justifica por esa comparación, no por la denominación NEMA ni por la potencia nominal aislada.

Prepará una placa adaptadora de motor reemplazable, un acoplamiento definido, espacio para encoder de salida y una interfaz común de salida. Si cambiás el motor también tendrás que revisar driver, fuente, acoplamiento, velocidad de entrada y límites térmicos. El encoder de salida mide lo que hace la articulación después de la transmisión; el conteo de pasos enviado solo informa lo que pediste.

El registro de ensayo puede empezar con esta tabla; una fila por condición y repetición:

| ID y revisión | Posición/ciclo | Fuerza y brazo de palanca | Torque | Velocidad real | Error ida/vuelta | Tiempo | Temperaturas inicial/final | Driver y corriente configurada | Resultado e inspección |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V3-001 | Pendiente | Pendiente | Pendiente | Pendiente | Pendiente | Pendiente | Pendiente | Pendiente | Pendiente |

Anotá también incertidumbre de fuerza, longitud y ángulo. Separá repetibilidad —volver al mismo lugar— de exactitud —llegar al valor correcto—. Un ensayo exitoso debe registrar explícitamente carga, velocidad, duración y configuración; «soporta X kg» sin alcance y postura no permite dimensionar el brazo.

Para la próxima sesión de taller, la entrega concreta es **V3 sujeto a una base, una medición angular externa, un giro completo de salida sin carga y el primer registro de repetibilidad**. En paralelo, guardá un ensamblaje simplificado hombro–codo con masas y longitudes variables. Con esos dos entregables podremos elegir una primera geometría física y calcular la carga de prueba sin suponer prestaciones del actuador.

Quedan pendientes el modelo exacto del NEMA 17, driver, alimentación, datos de impresión y masa de V3; también altura, alcance, carga y velocidad deseadas. El banco y el esquema paramétrico pueden avanzar mientras se definen. La elección definitiva de motores, rodamientos y secciones estructurales depende de esos datos y de las pruebas.
