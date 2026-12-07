# STL de los actuadores V3A 30:1

Piezas imprimibles de las versiones **vigentes**, con encoder en la cola del
motor (30M) y sin encoder (30). Exportadas de `STEP/actuadores/`, sin cambiar
dimensiones ni holguras. Los nombres que conservan `30E` pertenecen al reductor
común actual; no son las piezas del encoder lateral antiguo.

```text
STL/
├─ actuadores/
│  ├─ Hombro/
│  │  ├─ ConEncoder/   13 STL + LISTA_IMPRESION.csv
│  │  └─ SinEncoder/   10 STL + LISTA_IMPRESION.csv
│  └─ Codo/
│     ├─ ConEncoder/   13 STL + LISTA_IMPRESION.csv
│     └─ SinEncoder/   10 STL + LISTA_IMPRESION.csv
├─ probetas/           2 STL de calibración
├─ verificacion_mallas.json
├─ verificacion_perfil_disco.json
└─ verificacion_fdm/   informes automáticos por geometría única
```

Elegí **una articulación y una variante**. Cada carpeta es autocontenida: las
piezas compartidas están repetidas para que no haya que buscarlas en otra carpeta.
Hombro y codo usan las mismas geometrías impresas; su orientación de montaje y
tornillería se consultan en los STEP y sus listas de materiales.

## Cantidades

`LISTA_IMPRESION.csv` indica cuántas copias imprimir de cada archivo para **un
actuador**. En particular, imprimí **dos discos `CycloidalGear30_V3A.stl`**.

- **Con encoder:** 12 piezas del actuador (11 diseños) y 2 herramientas de
  montaje (`GalgaIman_V3A` y `CentradorChip_V3A`). Las herramientas se imprimen
  una vez y se reutilizan.
- **Sin encoder:** 11 piezas del actuador (10 diseños).

Los rodamientos, pasadores de acero, tornillos, tuercas, motor, sensores e imanes
se compran; sus cantidades siguen en `STEP/actuadores/<articulación>/<variante>/BOM.csv`.

## Ender-3

Se tomó como referencia un volumen útil de **220 × 220 × 250 mm**, común a la
[Ender-3 V2 y Ender-3 Pro según Creality](https://store.creality.com/au/blogs/all/ender-series-3d-printers-parameter-comparison).
La denominación «V2 Pro» se interpretó con ese volumen. Se asumió boquilla de
**0,4 mm** y capa de **0,2 mm** para la revisión FDM; no se leyó un perfil de tu
máquina. Todas las piezas entran individualmente sin dividirlas ni escalarlas.

Importá los STL en **milímetros, escala 100 %**. Están centrados en XY y
apoyados en Z=0, con la orientación indicada en el CSV. STL no almacena unidades,
cantidades, material ni ajustes del laminador.

Primero imprimí ambas probetas, planas, usando el material y los ajustes de las
piezas correspondientes. Revisá los ajustes con los rodamientos y pasadores
reales. Los STEP actuales usan `FIT = 0,1 mm` y pilotos de pasador de `3,8 mm`;
si las probetas piden otros valores, cambiá los parámetros del modelo, regenerá
los STEP y volvé a exportar los STL. **No escales la pieza completa para ajustar
un asiento.**

Como punto de partida, la [guía de impresión del proyecto](../docs/guia-impresion-compras-30e.md)
propone 4–5 perímetros y 40–50 % de relleno para carcasa, discos, porta-pines,
anillo, alojamiento y brida; 3 perímetros y 30 % para piezas pequeñas.
Son ajustes iniciales sin ensayo físico en estas piezas.

El CSV propone PLA para prototipos. Usá **PETG en el adaptador, las tapas del
motor y el porta-imán del motor**, como indica el diseño. La resistencia y el
desgaste de los discos bajo carga requieren ensayos; ver las guías del proyecto.
No se fija temperatura ni retracción porque dependen del filamento y la máquina.

Revisá la vista previa de capas y los soportes antes de laminar, en especial en
los puentes internos, alojamientos de tuercas, ventanas y abrazaderas de las
tapas. El porta-imán tiene el bolsillo del imán hacia arriba y el agujero del eje
hacia la cama: revisá el techo interior de ese agujero. Los informes FDM
detallan los voladizos y zonas finas detectados; no se añadieron soportes al STL.

Después de imprimir, **taladrá a Ø4,0 mm** los seis pilotos Ø3,8 del
`OutputCarrier30E_V3A` y los seis del `AnilloPines30E_V3A`, según el diseño.
El juego radial nominal de los pines de salida en los discos es de solo
**0,05 mm**: verificá que giren sin trabarse. Armado en
[guia-v3a30m.md](../docs/guia-v3a30m.md).

## Exportación y verificaciones

Son STL binarios, con tolerancia absoluta de mallado de **0,01 mm** y deflexión
angular de **0,03 rad (1,72°)**. En el spline periódico del disco se usa tolerancia
lineal **relativa de 0,01** para evitar el refinamiento excesivo del mallador;
una comparación independiente de su contorno con el STEP, discretizado a 0,001 mm,
dio una distancia de Hausdorff de **0,0071 mm** y una diferencia de volumen de
**0,0086 %**. Es una comparación numérica de contornos, no un ensayo de ajuste.
La exportación verifica cada geometría: un sólido
STEP válido, malla cerrada y conectada, normales coherentes, volumen positivo,
error de volumen menor al 0,5 %, apoyo en Z=0 y dimensiones dentro de la impresora.
Los resultados, dimensiones y hashes están en `verificacion_mallas.json`.
Se eliminan triángulos degenerados de área nula que puede generar el mallador:
en el porta-pines se quitaron diez, sin cambiar su volumen ni rellenar huecos.

### Hallazgos FDM pendientes de comprobar en el laminador

Las mallas son válidas. La revisión de fabricación detectó mínimos locales por
debajo de la regla general de pared de 0,8 mm para una boquilla de 0,4 mm:

| Pieza | Mínimo local muestreado |
| --- | ---: |
| `ShaftCam30_V3A` | 0,70 mm |
| `Stator30E_V3A` | 0,50 mm |
| `TapaMotorEncoder_V3A` y `TapaMotor_V3A` | 0,31 mm |
| `CentradorChip_V3A` | 0,75 mm |
| `ProbetaAjustes_V3A` | 0,72–0,78 mm en zonas locales |

Son mediciones locales muestreadas en la malla. Revisá en la vista previa de
capas si el laminador conserva esas zonas y si las paredes quedan continuas;
el detalle de las ubicaciones está en cada JSON. Se conservaron las dimensiones
de los STEP originales. Estas piezas **no tienen aprobación FDM completa** con
los parámetros de referencia; el ajuste físico y la resistencia necesitan ensayo.

También se detectaron puentes de unos 7 mm en el porta-pines y 5,1 mm en el
porta-imán, además de voladizos en la leva, carcasa y tapas. Revisá los soportes
sin bloquear los asientos ni los huecos funcionales. Las probetas tienen avisos
en los detalles pequeños de los rótulos; sus ajustes se prueban con componentes
reales.

Resultado de la revisión: **18 geometrías evaluadas, 12 OK y 6 con errores de
espesor según la regla general indicada**, incluidas las dos tapas como diseños
distintos y la probeta de ajustes. Los OK pueden conservar avisos de puentes o
detalles. Los límites son reglas generales de fabricación; no son una validación
de tu impresora ni de la carga admisible del actuador.

`verificacion_fdm/` contiene la revisión automática con reglas generales para
FDM, PLA/PETG, boquilla de 0,4 mm y capa de 0,2 mm. El código de salida registrado
significa: 0 = OK en lo evaluado, 1 = hay errores según esas reglas, 2 = falló el
comando, 3 = no se pudo evaluar completamente. Los avisos no equivalen a una
impresión ensayada. La malla no permite evaluar todos los agujeros como agujeros,
los detalles grabados ni los pines; los espesores se muestrean. No se comprobaron
resistencia, tolerancias reales, temperatura, ajuste físico ni un G-code.

Para regenerar desde la raíz del repositorio (Python con CadQuery y trimesh):

```bash
uv run --with cadquery --with trimesh python STEP/scripts/exportar_stl_actuadores.py
# Con cad instalado, para actualizar también los informes FDM:
uv run --with cadquery --with trimesh python STEP/scripts/exportar_stl_actuadores.py --dfm
```

La exportación lee los STEP existentes; no ejecuta los generadores de diseño.
