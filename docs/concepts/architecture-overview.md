# Arquitectura General

El plugin está organizado en capas con responsabilidades claras.

## Objetivo de diseño

La intención del paquete es separar:

- contratos de entrada y salida
- parsing y rendering de Markdown
- planificación de operaciones WikiOps
- recursos empaquetados

Esto permite razonar mejor sobre qué parte valida, cuál transforma y cuál decide las operaciones finales.

## Mapa de capas

### `src/nequi_datamind/models/`

Define los contratos tipados del dominio.

Incluye:

- comandos: `CreateTribeCommand`, `CreateDpCommand`, `UpdateDpCommand`
- configuración: `NequiDataMindConfig`, `NequiDataMindInput`
- contenido: `InventoryRow`, `DataProductInfo`, `DataProductOutput`, `DataProductDagRow`, `DataProductAdditionalInfo`
- patches: `DataProductPagePatch` y sus subtipos
- documentos parseados: `TribePageDocument`, `DataProductPageDocument`

Responsabilidad:

- validar shape del input
- dar contratos internos estables

No hace:

- parsing de markdown
- rendering
- planificación de operaciones

### `src/nequi_datamind/parser/`

Contiene el conocimiento de Markdown y bloques managed.

Submódulos relevantes:

- `blocks.py`: extracción y reemplazo de bloques managed
- `markdown.py`: utilidades genéricas de tablas y links
- `sections.py`: parse/render de `inventory`, `dp-info`, `outputs`, `dags`, `additional_info`
- `documents.py`: parseo de página completa
- `patching.py`: merge y patching de estructuras

Responsabilidad:

- leer markdown existente
- transformar modelos en markdown
- aplicar merges lógicos sobre datos parseados

No hace:

- decidir qué comando corre
- decidir qué `ChangeSet` se devuelve
- subir assets

### `src/nequi_datamind/rendering.py`

Renderiza páginas nuevas a partir de templates Jinja y modelos ya validados.

Responsabilidad:

- cargar templates desde resources
- renderizar la página inicial de tribu o Data Product

### `src/nequi_datamind/plugin/`

Es la capa de planificación de WikiOps.

Submódulos relevantes:

- `entrypoint.py`: clase pública `NequiDataMindPlugin`
- `plans/`: un plan por comando
- `helpers/`: validación, links, assets y actualización de managed blocks

Responsabilidad:

- recibir `ExecutionContext`
- validar config e input
- seleccionar el plan correcto según `command.type`
- producir `ChangeSet`

### `src/nequi_datamind/resources/`

Incluye los recursos empaquetados del plugin.

Contiene:

- templates Jinja
- ejemplos YAML

### `tests/`

La suite prueba la arquitectura por capas:

- modelos
- parser
- rendering
- helpers del plugin
- planes
- entrypoint

## Flujo de alto nivel

El flujo general de una ejecución es:

1. el host carga el plugin `nequi.datamind`
2. el host entrega `plugin_config` e `input_data`
3. `NequiDataMindPlugin` valida ambos payloads
4. el plugin usa `command.type` para resolver el plan adecuado
5. el plan inspecciona documentos/referencias del contexto
6. el plan usa parser, rendering y helpers para construir operaciones
7. se devuelve un `ChangeSet` con operaciones, warnings y notes

## Qué parte toca cada responsabilidad

| Responsabilidad | Capa |
|---|---|
| Validar el input YAML | `models/` + `plugin/helpers/validation.py` |
| Elegir plan por comando | `plugin/plans/registry.py` |
| Parsear tablas y bloques managed | `parser/` |
| Renderizar página nueva | `rendering.py` |
| Resolver links de inventario | `plugin/helpers/links.py` |
| Resolver assets de `additional_info` | `plugin/helpers/assets.py` |
| Construir `ChangeSet` | `plugin/plans/*` |

## Punto de extensión recomendado

Si el plugin crece, esta es la guía práctica:

- nuevos campos del dominio: `models/`
- nuevos bloques managed: `parser/sections.py` y `parser/documents.py`
- nuevos comportamientos por comando: `plugin/plans/`
- validaciones o utilidades transversales del plugin: `plugin/helpers/`

## Siguiente lectura

- [`command-lifecycle.md`](command-lifecycle.md)
- [`managed-blocks.md`](managed-blocks.md)
- [`input-adaptation.md`](input-adaptation.md)
