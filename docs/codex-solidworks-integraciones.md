Integraciones de Codex con SolidWorks. Consulta realizada el 13 de noviembre de 2026.

**Sí: existen integraciones comunitarias para diseñar en SolidWorks desde Codex mediante servidores MCP.** MCP permite que Codex invoque herramientas de otra aplicación: por ejemplo, crear un croquis, extruir una pieza o consultar geometría. Codex admite servidores MCP locales por STDIO. [Documentación oficial de Codex](https://developers.openai.com/codex/mcp).

La búsqueda de «SolidWorks» en el catálogo de plugins disponible en esta sesión no devolvió resultados. Esa búsqueda no es exhaustiva; pueden existir otras opciones en el [directorio de plugins](https://chatgpt.com/plugins). Los proyectos encontrados abajo se configuran como servidores MCP externos y no deben confundirse con una integración oficial de OpenAI o Dassault Systèmes.

| Proyecto comunitario | Capacidades declaradas por sus autores | Qué revisar para tu caso |
| --- | --- | --- |
| [HarrierPigeon/Solidworks-MCP-Server](https://github.com/HarrierPigeon/Solidworks-MCP-Server) | Croquis, operaciones de sólidos, ensamblajes con relaciones, ecuaciones, propiedades de masa, interferencias y capturas. Incluye instrucciones para Codex. | Es una opción para explorar tanto piezas como ensamblajes del brazo; hay que verificar compatibilidad con tu instalación. |
| [hjbaard/SolidWorks-MCP](https://github.com/hjbaard/SolidWorks-MCP) | Modelado paramétrico, edición de piezas existentes, ensamblajes, comprobaciones geométricas y exportación. Tiene una prueba de compatibilidad incorporada. | El autor declara pruebas con SolidWorks 2026; versiones anteriores no están verificadas. Requiere plantillas de pieza Y-up y SolidWorks abierto. |
| [Xuan-BOMS/soildworks-mcp](https://github.com/Xuan-BOMS/soildworks-mcp) | Integración orientada a Codex con Python y un puente C#: piezas, croquis básicos, extrusiones, cortes, redondeos y chaflanes. | Requiere Windows, Python 3.11+, .NET SDK 8+ y bibliotecas de SolidWorks. Documenta una limitación en la combinación de cuerpos. El nombre del repositorio se escribe «soildworks». |

Revisé la documentación de esos repositorios; **no instalé ni probé estos servidores con tus archivos**. Sus listas de funciones describen lo que publican los autores, no una garantía de que todas las operaciones funcionen en tu versión.

Para una primera evaluación de tu proyecto, consideraría **hjbaard/SolidWorks-MCP**, porque documenta una prueba de compatibilidad y operaciones útiles para el brazo. Es una elección preliminar basada en su documentación. El proyecto requiere Windows, SolidWorks instalado, con licencia y abierto, y Python 3.11 o superior; su inicio rápido utiliza `uv`. [Requisitos y compatibilidad del proyecto](https://github.com/hjbaard/SolidWorks-MCP#requirements-and-compatibility).

El esquema de conexión sería:

`Codex local → servidor MCP → API COM de SolidWorks → piezas y ensamblajes`

Este workspace está en Linux. Los puentes revisados dependen de la automatización COM de Windows, por lo que la evaluación más directa consiste en ejecutar Codex y el servidor en la computadora Windows donde usás SolidWorks. Configurar un servidor local en esa computadora no lo conecta automáticamente a esta conversación.

Después de instalar los requisitos en Windows y revisar el proyecto elegido, estos serían comandos propuestos para evaluar el de hjbaard:

```powershell
# Ejecutar en Windows con SolidWorks abierto.
# Descarga y ejecuta el paquete comunitario; no fue ejecutado en esta sesión.
uvx solidworks-mcp --selftest

# Registrar el servidor en Codex local después de comprobar compatibilidad.
codex mcp add solidworks -- uvx solidworks-mcp
codex mcp list
```

El primer comando procede del proyecto. El comando de registro combina su ejecutable documentado con la sintaxis oficial de Codex; esa combinación todavía no se probó aquí. La prueba de compatibilidad crea piezas pequeñas y las cierra sin guardar según el autor. [Inicio y prueba del servidor](https://github.com/hjbaard/SolidWorks-MCP), [registro de servidores en Codex](https://developers.openai.com/codex/mcp).

Para tu actuador V3 y el brazo, propondría esta primera demostración sobre una copia de trabajo:

1. Conectar y consultar el documento activo y las herramientas disponibles.
2. Crear una placa de prueba sencilla, con dimensiones explícitas, para comprobar croquis, extrusión y agujeros.
3. Abrir una copia de V3 y comprobar qué dimensiones, componentes y propiedades puede leer realmente.
4. Crear el esqueleto paramétrico hombro–codo y una primera horquilla de soporte, con cotas que definamos previamente.
5. Reconstruir, comprobar geometría y guardar el resultado con otro nombre para revisarlo en SolidWorks.

Son tareas propuestas para validar la integración, no operaciones ya realizadas. Automatizar CAD puede acelerar el modelado, pero los cálculos de torque, las condiciones de apoyo y las pruebas de V3 siguen determinando si el diseño funciona. La guía mecánica está en [Pruebas de V3 y diseño del brazo](guia-v3-pruebas-y-diseno-brazo.md).

Para elegir y preparar una instalación concreta faltaría saber **qué versión de SolidWorks usás y si está en una computadora Windows, una máquina virtual o una instalación separada de este entorno Linux**. No se modificó la configuración de Codex ni se instaló ningún paquete en esta consulta.
