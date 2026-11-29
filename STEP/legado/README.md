# Versiones anteriores

Quedan como referencia; para imprimir usá [../actuadores](../actuadores/README.md).

| Carpeta | Qué es | Guía |
|---|---|---|
| `V3A_salida/` | STEP de control de `actuator_v3a_salida.py`: piezas nuevas del V3A en coordenadas del ensamblaje original, eslabón de prueba | [guia-v3a-componentes-ensamble-ensayos.md](../../docs/guia-v3a-componentes-ensamble-ensayos.md) |
| `30/` | Primer reductor 30:1 (pines de salida impresos) | [guia-v3a30.md](../../docs/guia-v3a30.md) |
| `30E/` | 30:1 con encoder lateral por engranaje. Su reductor y pines de salida siguen en los actuadores vigentes | [guia-v3a30e.md](../../docs/guia-v3a30e.md) |

`30/` y `30E/` se arman solas como las carpetas de `actuadores/`: STEP, BOM, macro, `piezas/` y `ensamblaje_sw/`. Las regeneran `../scripts/actuator_v3a30.py` y `../scripts/actuator_v3a30e.py`.
