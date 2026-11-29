# Brazo V3A

Brazo de dos articulaciones con pinza, con los actuadores V3A **19:1** originales. Los actuadores vigentes (30:1, con y sin encoder) están en [../actuadores](../actuadores/README.md); el brazo todavía no los usa.

| Archivo | Contenido |
|---|---|
| `Brazo_V3A.STEP` | Brazo completo armado |
| `ActuatorV3A_Completo.STEP` | Un actuador 19:1 solo |
| `Pinza_V3A.STEP` | Pinza sola |
| `BOM_Brazo_V3A.csv`, `BOM_ActuatorV3A.csv`, `BOM_Pinza_V3A.csv` | Listas de materiales |
| `ArmarBrazo_V3A.bas` | Macro de SolidWorks: arma `Brazo_V3A.SLDASM` y sus subensamblajes |
| `ensamblaje_sw/colocaciones.csv` | Colocaciones que lee la macro |
| `piezas/` | Copia de las piezas que usa la macro |

Lo generan los scripts de `../scripts/` (no editar a mano). Orden y uso en [docs/guia-scripts-python-v3a.md](../../docs/guia-scripts-python-v3a.md); armado en [docs/guia-brazo-v3a-armado.md](../../docs/guia-brazo-v3a-armado.md).
