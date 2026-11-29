# Actuador V3A 30:1

Reemplazo directo del reductor 19:1. Cambian la carcasa, los discos y la leva; el porta-pines, el alojamiento, la brida, el adaptador del motor, los rodamientos y la tornillería son los mismos del V3A. El actuador mantiene medidas exteriores, orejas e interfaz de salida, así que entra en el bícep, el antebrazo y el soporte de banco sin cambios.

**Estado:** verificado en el modelo, sin imprimir ni ensayar.

## Qué cambia

| Dato | 19:1 | 30:1 |
|---|---|---|
| Pines del anillo | 20, impresos con la carcasa, Ø7,3 | **31 pasadores de acero ISO 8734 4 m6 × 24** |
| Lóbulos del disco | 19 | **30** |
| Radio del círculo de pines | 28 | 28 |
| Excentricidad | 1,0 | **0,65** (K1 = 0,72) |
| Holgura del perfil | 0,21 a 0,48 (medida en el original) | 0,20 constante |
| Agujeros de salida del disco | Ø6 | Ø5,4 |
| Pared de la carcasa detrás de los pines | 2,0 mm | 3,6 mm |

## Archivos

| Archivo | Contenido |
|---|---|
| `STEP/scripts/actuator_v3a30.py` | Genera y verifica todo lo de abajo |
| `STEP/piezas/Stator30_V3A.STEP` | Carcasa con 31 ranuras |
| `STEP/piezas/CycloidalGear30_V3A.STEP` | Disco de 30 lóbulos (se imprimen 2) |
| `STEP/piezas/ShaftCam30_V3A.STEP` | Leva con excentricidad 0,65 y agujero en D |
| `STEP/piezas/Pin_4x24_ISO8734.STEP` | Pasador del anillo |
| `STEP/legado/30/ActuatorV3A30_Completo.STEP` | Actuador armado, 71 instancias |
| `STEP/legado/30/BOM_ActuatorV3A30.csv` | Lista de materiales |
| `STEP/legado/30/ensamblaje_sw/colocaciones_v3a30.csv` | Colocaciones para la macro |
| `STEP/legado/30/ArmarActuador_V3A30.bas` | Macro de SolidWorks: crea los SLDPRT y `ActuadorV3A30.SLDASM` |

Para regenerar los archivos:

```bash
python STEP/scripts/actuator_v3a30.py     # lee STEP/fuente/ActuatorV3.STEP
```

El script necesita que ya existan los `piezas/*.STEP` del V3A (los genera `exportar_piezas_v3a.py`).

## SolidWorks

1. Copiá a la máquina con Windows la carpeta `STEP/legado/30/` completa (trae su `piezas/` y `ensamblaje_sw/`).
2. Abrí Herramientas > Macro > Nueva y guardala como `STEP\legado\30\ArmarActuador_V3A30.swp`.
3. En el editor VBA: Archivo > Importar archivo > `ArmarActuador_V3A30.bas`. Borrá el módulo vacío y ejecutá `main`.

La macro solo convierte los STEP que todavía no tienen su SLDPRT, así que las piezas compartidas con el brazo usan el mismo SLDPRT. El ensamblaje se guarda como `ensamblaje_sw\ActuadorV3A30.SLDASM`.

## Compras adicionales por actuador

| Componente | Cantidad |
|---|---:|
| Pasador cilíndrico templado ISO 8734 4 m6 × 24 | 31 |

El resto es igual al V3A (ver `guia-v3a-componentes-ensamble-ensayos.md`). Ya no hacen falta los pines impresos.

## Impresión

- **Discos:** apoyados planos. Imprimí los dos con la misma configuración y marcá una cara con fibra en cada uno.
- **Carcasa:** con la base sobre la cama. Las ranuras salen a Ø4,1. Probá un pasador antes de armar: tiene que deslizar con la mano. Si traba, repasá la ranura con una broca de 4 mm a mano.
- **Leva:** vertical, como la del V3A.

## Armado (diferencias con el V3A)

1. **Pasadores:** con la carcasa vacía, metelos desde arriba en las 31 ranuras hasta que apoyen en el fondo (1 mm dentro de la base). La boca de la ranura mide 3,8 mm, así que no se caen hacia adentro. Quedan 1 mm por debajo de la cara superior.
2. **MR148 y leva:** igual que en el V3A.
3. **Disco inferior:** con la cara marcada hacia abajo.
4. **Disco superior:** **dado vuelta, con la cara marcada hacia arriba.** Es la misma pieza girada 180°. Si los dos quedan con la misma cara arriba, los pines de salida no entran en los dos discos a la vez.
5. **Porta-pines, alojamiento, brida y orejas:** igual que en el V3A. El alojamiento tapa los pasadores por arriba y los retiene.

Los pasadores pueden girar en sus ranuras. Eso está previsto: rodar reduce la fricción contra el disco.

## Verificaciones del modelo

Todas salen de `actuator_v3a30.py`:

| Verificación | Resultado |
|---|---|
| Leva reconstruida con e = 1 contra `ShaftCam_V3A` | Igual. La original tiene dos huecos internos en el collar (19,9 mm³), que en la nueva son macizos |
| Socavado del perfil | No hay: el perfil queda a 2,200 mm de toda la curva teórica |
| Holgura disco–pines en una vuelta completa del disco | 0,199–0,200 mm en los dos discos |
| Disco superior = inferior dado vuelta | Coinciden con una diferencia de 0,003 mm |
| Interferencias 3D | Ninguna, en la pose de referencia y con la leva en otras tres posiciones |

## Cargas estimadas

Fuerzas calculadas con Blanche y Yang (1989), suponiendo que cada disco toma el 55 % del torque. Contacto de Hertz entre el pasador de acero y el disco de PLA (E = 3,5 GPa), con la curvatura real del perfil en cada contacto.

| Torque de salida | Fuerza máxima por pasador del anillo | Contacto pasador–disco | Fuerza por pin de salida | Flexión del pin de salida (PLA, Ø4) |
|---:|---:|---:|---:|---:|
| 2,0 N·m | 7 N | 40 MPa | 41 N | **97 MPa** |
| 4,6 N·m | 17 N | 60 MPa | 94 N | **224 MPa** |
| 8,4 N·m | 31 N | 81 MPa | 171 N | **409 MPa** |

## Límites conocidos

- **Los pines de salida del porta-pines son el punto débil, también en el 19:1.** Son de PLA, de Ø4 y están en voladizo unos 15 mm hasta el disco inferior. Se imprimen verticales, así que la flexión tracciona entre capas, donde el PLA aguanta del orden de 20–40 MPa. Con esa resistencia el límite está entre **0,4 y 0,8 N·m de salida**, muy por debajo de lo que dan el motor y la reducción. **No hagas el ensayo de carga del V3A por encima de unos 0,5 N·m hasta cambiar el porta-pines.** Hay que pasar a pines de acero apoyados en los dos extremos.
- **Contacto pasador–disco:** a 4,6 N·m el contacto llega a unos 60 MPa, que está en el orden de la resistencia a compresión del PLA impreso. Hay que esperar desgaste o deformación de los lóbulos con carga sostenida. Si aparece, conviene imprimir los discos en un material más resistente al desgaste (PA o PA-CF) o ensancharlos.
- **Huelgo:** no está calculado. Medilo con el ensayo de juego de la guía V3A: con 0,20 mm de holgura y 30 lóbulos debería ser parecido o menor que el del 19:1.
- **Valores de catálogo que hay que confirmar:** las propiedades del PLA y la resistencia entre capas dependen del filamento y de la impresión.
