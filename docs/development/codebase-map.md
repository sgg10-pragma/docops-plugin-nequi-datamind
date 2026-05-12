# Mapa Del Código

Esta guía describe dónde vive cada responsabilidad en el paquete actual.

## Vista general

```text
src/nequi_datamind/
  __init__.py
  models/
  parser/
  plugin/
  rendering.py
  utils.py
  resources/

tests/
  conftest.py
  models/
  parser/
  rendering/
  plugin/
```

## `src/nequi_datamind/__init__.py`

Expone la clase pública del plugin:

- `NequiDataMindPlugin`

Ese export es importante porque el entrypoint del paquete apunta a:

- `nequi_datamind:NequiDataMindPlugin`

## `src/nequi_datamind/models/`

### Responsabilidad

Definir contratos tipados y estables.

### Archivos

- `base.py`
  - modelo base estricto
- `common.py`
  - constantes y value objects compartidos
- `content.py`
  - modelos de contenido completo
- `patches.py`
  - modelos de actualización parcial
- `documents.py`
  - modelos parseados desde markdown
- `commands.py`
  - comandos discriminados por `type`
- `config.py`
  - config del plugin e input raíz

### Cuándo tocar esta carpeta

- si agregas campos nuevos al input
- si agregas nuevos contratos de patch
- si necesitas reexportar nuevos tipos públicos

## `src/nequi_datamind/parser/`

### Responsabilidad

Entender y producir markdown estructurado.

### Archivos

- `blocks.py`
  - extracción y reemplazo de managed blocks
- `markdown.py`
  - utilidades genéricas de links, tablas y detalles markdown
- `sections.py`
  - parse/render por sección de negocio
- `documents.py`
  - parse de páginas completas
- `patching.py`
  - merge y patching de estructuras tipadas

### Cuándo tocar esta carpeta

- si cambias el formato de una tabla
- si agregas un bloque managed nuevo
- si cambia la semántica de patch sobre markdown existente

## `src/nequi_datamind/rendering.py`

### Responsabilidad

Renderizar páginas nuevas desde templates y modelos.

### Cuándo tocar este archivo

- si agregas nuevas variables al template
- si cambias cómo se serializa una fila de inventario
- si agregas una sección inicial a la página de Data Product

## `src/nequi_datamind/utils.py`

### Responsabilidad

Soporte transversal para recursos empaquetados.

Actualmente contiene:

- `PackageResourceProvider`

## `src/nequi_datamind/plugin/`

### Responsabilidad

Transformar config + input + contexto en `ChangeSet`.

### Archivos

- `entrypoint.py`
  - clase pública del plugin
- `plans/registry.py`
  - mapa `command.type -> plan`
- `plans/create_tribe.py`
  - planificación de creación de tribus
- `plans/create_dp.py`
  - planificación de creación de páginas hijas e inventario
- `plans/update_dp.py`
  - planificación de updates de bloques managed
- `helpers/validation.py`
  - validación y normalización de config/input
- `helpers/links.py`
  - resolución de targets del inventario
- `helpers/assets.py`
  - planificación de assets estructurados y de `additional_info`
- `helpers/managed_blocks.py`
  - actualización concreta de bloques managed

### Cuándo tocar esta carpeta

- si agregas un comando nuevo
- si cambias el orden o la lógica de planificación
- si introduces nuevos warnings/notes

## `src/nequi_datamind/resources/`

### Responsabilidad

Empaquetar templates y ejemplos reales del plugin.

### Archivos actuales

- `resources/templates/datamind-new-tribe-page.jinja`
- `resources/templates/datamind-new-dp-page.jinja`
- `resources/examples/create_tribe_input.yaml`
- `resources/examples/create_dp_input.yaml`
- `resources/examples/update_dp_input.yaml`

## `tests/`

### Responsabilidad

Verificar comportamiento por capas.

### Estructura actual

- `tests/conftest.py`
  - fixtures compartidas
- `tests/models/`
  - validación de contratos
- `tests/parser/`
  - parsing, rendering y patching de markdown
- `tests/rendering/`
  - render sobre templates
- `tests/plugin/`
  - helpers, planes y entrypoint
- `tests/test_utils_resources.py`
  - provider de resources

## Guía rápida para cambios futuros

### Si agregas un nuevo campo en un comando

Toca normalmente:

- `models/commands.py`
- `models/content.py` o `models/patches.py`
- `rendering.py` o `parser/` según corresponda
- `plugin/plans/*`
- tests asociados

### Si agregas un nuevo bloque managed

Toca normalmente:

- `models/documents.py` si el documento parseado debe exponerlo
- `parser/sections.py`
- `parser/documents.py`
- `plugin/helpers/managed_blocks.py`
- `plugin/plans/update_dp.py` y/o `create_dp.py`
- templates
- tests

### Si agregas nuevos assets de markdown libre

Revisa especialmente:

- `models/content.py`
- `models/patches.py`
- `plugin/helpers/assets.py`
- documentación en `docs/reference/additional-info-assets.md`

## Siguiente lectura

- [`testing.md`](testing.md)
- [`../concepts/architecture-overview.md`](../concepts/architecture-overview.md)
