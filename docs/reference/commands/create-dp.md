# Comando `create_dp`

## Propósito

Crea una página hija de Data Product, sube el asset de arquitectura, opcionalmente sube assets referenciados desde `additional_info`, y actualiza la tabla `inventory` de la página de tribu.

## Shape del input

Ver ejemplo real completo:

- [`../../../src/nequi_datamind/resources/examples/create_dp_input.yaml`](../../../src/nequi_datamind/resources/examples/create_dp_input.yaml)

## Campos raíz

| Campo | Requerido | Descripción |
|---|---|---|
| `type` | sí | Debe ser `create_dp` |
| `tribe_page_alias` | sí | Alias de la página de tribu ya existente |
| `status` | sí | Estado que quedará en el inventario |
| `platform` | sí | Plataforma que quedará en el inventario |
| `page` | sí | Contenido inicial de la página de Data Product |
| `child_title` | no | Título real de la página hija |
| `inventory_name` | no | Nombre visible de la fila del inventario |
| `documentation_path` | no | Target explícito del link en inventario |
| `documentation_link_label` | no | Label del link en inventario |
| `link_strategy` | no | Estrategia de derivación de link |

## `page`

`page` corresponde a `DataProductPageCreate`.

### Campos principales

| Campo | Requerido | Sección resultante |
|---|---|---|
| `name` | sí | título visible de la página |
| `service_id` | sí | badge de Service ID |
| `github_link` | sí | enlace del repositorio |
| `info` | sí | bloque `dp-info` |
| `outputs` | no | tabla `dp-outputs` |
| `dags` | no | tabla `dp-dags-docs` |
| `assets.arch_diagram` | sí salvo default en config | bloque y upload de arquitectura |
| `additional_info` | no | bloque `dp-additional-info` |

## Resolución del link de documentación para inventario

Si `documentation_path` viene explícito, ese valor gana.

Si no viene, la resolución depende de `link_strategy` o `default_link_strategy`.

Opciones:

- `explicit_path`
  - si no hay path explícito, el link queda vacío y se emite `documentation_link_omitted`
- `derived_child_path`
  - se construye a partir de `parent.ref.locator.path` + `child_title`
- `parent_remote_url`
  - se reescribe el `pagePath` dentro de `tribe_doc.metadata.remote_url`
  - si no existe `remote_url`, se hace fallback al path derivado y se emite `documentation_link_fell_back_to_path`

## Assets

### `page.assets.arch_diagram`

Es el asset estructurado obligatorio para crear la sección de arquitectura.

Resolución:

1. `command.page.assets.arch_diagram`
2. `plugin_config.default_dp_assets.arch_diagram`

Si ninguno existe, el plan devuelve el warning `missing_dp_architecture_asset` y no genera operaciones.

Si `plugin_config.default_dp_assets.arch_diagram` existe y está marcado como no sobreescribible, el comando no puede reemplazarlo desde `page.assets.arch_diagram`.

### `page.additional_info.assets`

Se manejan por separado y solo si están referenciados por imágenes dentro de `page.additional_info.markdown_content`.

Más detalle en:

- [`../additional-info-assets.md`](../additional-info-assets.md)

## Operaciones esperadas

En el caso normal, el plan devuelve:

1. `PutAssetOperation` para `arch_diagram`
2. `PutAssetOperation` por cada asset referenciado desde `additional_info`
3. `CreateChildDocumentOperation` para la nueva página hija
4. `UpdateDocumentOperation` para actualizar el inventario de la tribu

## Comportamientos parciales importantes

### Falta bloque `inventory`

Si `strict_managed_blocks=true`:

- la página hija sí se crea
- el inventario central no se actualiza
- se emite `missing_inventory_block`

Si `strict_managed_blocks=false`:

- el bloque puede anexarse

### No se puede parsear la tabla del inventario

Se emite `inventory_parse_failed` y se conserva el resto del plan sin actualizar el inventario.

### Hay filas duplicadas por nombre

Si varias filas del inventario coinciden con el nombre normalizado, el plugin las consolida y emite `duplicate_inventory_rows_replaced`.

## Recomendaciones

- define `child_title` si el título del wiki debe diferir de `page.name`
- usa `inventory_name` si el nombre visible del inventario debe diferir del de la página
- declara siempre `arch_diagram` o configúralo por defecto
- si usas imágenes en `additional_info`, decláralas con `asset://key`

## Diagnósticos asociados

Warnings frecuentes:

- `missing_dp_architecture_asset`
- `missing_inventory_block`
- `inventory_parse_failed`
- `duplicate_inventory_rows_replaced`
- `additional_info_assets_not_referenced`
- `additional_info_asset_refs_invalid`
- `additional_info_asset_keys_invalid`
- `additional_info_asset_keys_reserved`
- `additional_info_asset_refs_missing`

Notes frecuentes:

- `documentation_link_omitted`
- `documentation_link_derived_from_path`
- `documentation_link_derived_from_remote_url`
- `documentation_link_fell_back_to_path`

## Siguiente lectura

- [`update-dp.md`](update-dp.md)
- [`../additional-info-assets.md`](../additional-info-assets.md)
