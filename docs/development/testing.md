# Testing

La suite está organizada por capas para reflejar la arquitectura real del plugin.

## Cómo ejecutar la suite completa

```bash
poetry run pytest -q
```

## Cómo ejecutar un subconjunto

```bash
poetry run pytest tests/parser -q
poetry run pytest tests/plugin -q
poetry run pytest tests/rendering -q
```

## Organización de tests

### `tests/conftest.py`

Contiene fixtures reutilizables para:

- pages de ejemplo
- assets de ejemplo
- `ExecutionContext`
- `DocumentRef`
- provider de resources
- instancia del plugin

### `tests/models/`

Prueba:

- defaults
- aliases externos
- discriminación de comandos
- validación estricta

### `tests/parser/`

Prueba:

- managed blocks
- parsing de tablas y links
- render de secciones
- parse de documentos completos
- patching de info, outputs, dags y additional info

### `tests/rendering/`

Prueba:

- render desde templates reales
- variables obligatorias
- render de arquitectura y additional info

### `tests/plugin/`

Prueba:

- helpers
- registry
- planes por comando
- entrypoint del plugin

### `tests/test_utils_resources.py`

Prueba:

- `PackageResourceProvider`
- lectura y listado de resources empaquetados

## Estrategia de cobertura

La suite busca cubrir tres niveles.

### Nivel 1. Unidad

Ejemplos:

- `parse_markdown_link`
- `replace_or_append_managed_block`
- `merge_info_patch`
- `plan_additional_info_asset_operations`

### Nivel 2. Integración liviana

Ejemplos:

- `parse_dp_page` con contenido renderizado real
- `render_new_dp_page` con templates reales
- `create_dp.build_changeset(...)`

### Nivel 3. Comportamiento público

Ejemplo:

- `NequiDataMindPlugin.plan(...)`

## Qué validar cuando hagas cambios

### Si cambias templates

Corre al menos:

```bash
poetry run pytest tests/rendering tests/parser tests/test_utils_resources.py -q
```

### Si cambias `additional_info` o assets

Corre al menos:

```bash
poetry run pytest tests/plugin/helpers/test_assets.py tests/plugin/plans/test_create_dp.py tests/plugin/plans/test_update_dp.py -q
```

### Si cambias planes del plugin

Corre al menos:

```bash
poetry run pytest tests/plugin -q
```

## Recomendaciones para nuevos tests

- usa fixtures de `tests/conftest.py` antes de crear builders locales
- prueba contracts públicos cuando el cambio toque comportamiento observable
- evita tests demasiado acoplados a detalles internos irrelevantes
- para markdown, prueba con contenido realista y no solo con strings mínimos

## Casos delicados que conviene proteger

- preservación de delimitadores managed
- semántica de `strict_managed_blocks`
- alias externo `schema`
- reuse de `asset://arch_diagram`
- uploads solo de assets referenciados en `additional_info`
- warnings/notes críticos del planning

## Siguiente lectura

- [`codebase-map.md`](codebase-map.md)
- [`../reference/diagnostics.md`](../reference/diagnostics.md)
