# Comando `update_dp`

## Propósito

Actualiza secciones managed de una página de Data Product existente y, cuando aplica, sube assets asociados.

## Shape del input

Ver ejemplo real completo:

- [`../../../src/nequi_datamind/resources/examples/update_dp_input.yaml`](../../../src/nequi_datamind/resources/examples/update_dp_input.yaml)

## Campos raíz

| Campo | Requerido | Descripción |
|---|---|---|
| `type` | sí | Debe ser `update_dp` |
| `dp_page_alias` | sí | Alias del documento a actualizar |
| `patch` | sí | Patch parcial sobre contenido managed |

## Estructura de `patch`

| Campo | Tipo | Efecto |
|---|---|---|
| `info` | `DataProductInfoPatch` | merge sobre `dp-info` |
| `outputs` | `DataProductOutputTablePatch` | patch sobre `dp-outputs` |
| `dags` | `DataProductDagTablePatch` | patch sobre `dp-dags-docs` |
| `assets` | `DataProductPageAssets` | reemplazo de `arch_diagram` |
| `additional_info` | `DataProductAdditionalInfoPatch` | merge sobre `dp-additional-info` y assets explícitos |

## Orden real de aplicación

El plan hoy ejecuta en este orden:

1. `patch.info`
2. `patch.outputs`
3. `patch.dags`
4. `patch.assets.arch_diagram`
5. `patch.additional_info`

Esto importa porque `additional_info` puede reutilizar `asset://arch_diagram` si el asset ya quedó disponible en la misma ejecución.

## Semántica por sección

### `patch.info`

Merge parcial sobre el bloque `dp-info`.

Reglas:

- campo ausente: se conserva el valor actual
- campo presente con valor: reemplaza
- campo presente con `null`: limpia a vacío o lista vacía según el campo

### `patch.outputs`

Orden del patch:

1. `replace_all`
2. `delete`
3. `update`
4. `append`

Clave de matching:

- `(schema, table_name)`

Warnings posibles:

- `output_rows_not_found_for_update`
- `output_rows_not_found_for_delete`

### `patch.dags`

Orden del patch:

1. `replace_all`
2. `delete`
3. `update`
4. `append`

Clave de matching:

- `name`

Warnings posibles:

- `dag_rows_not_found_for_update`
- `dag_rows_not_found_for_delete`

### `patch.assets.arch_diagram`

Si viene, el plugin:

- asegura la sección `dp-architecture`
- genera `PutAssetOperation`
- si no hay cambios efectivos de markdown pero sí hay asset nuevo, devuelve solo operaciones de asset

### `patch.additional_info`

Permite dos cosas:

- cambiar el markdown libre
- declarar assets explícitos referenciables por `asset://key`

Reglas del markdown:

- `markdown_content` ausente: conserva el actual
- `markdown_content` con valor: reemplaza el contenido resultante
- `markdown_content: null`: limpia a vacío

Reglas de assets:

- solo se suben keys referenciadas por imágenes
- keys no referenciadas generan warning y no se suben
- refs faltantes o inválidas bloquean la parte de `additional_info`
- `arch_diagram` puede referenciarse, pero no declararse en `additional_info.assets`

## Strict mode y bloques faltantes

### Si falta `dp-additional-info`

- `strict_managed_blocks=true`: warning `missing_dp_additional_info_block`
- `strict_managed_blocks=false`: el bloque se puede anexar si el contenido resultante no está vacío

### Si falta `dp-architecture`

- `strict_managed_blocks=true`: warning `missing_dp_architecture_block`
- `strict_managed_blocks=false`: el bloque se puede anexar

### Si faltan `dp-info`, `dp-outputs` o `dp-dags-docs`

Se omiten con warning. No se auto crean hoy.

## Resultado esperado

El plan puede devolver:

- solo `PutAssetOperation`
- solo `UpdateDocumentOperation`
- ambos
- solo warnings y notes

## Caso `no_changes`

Si no hubo cambio efectivo de contenido ni assets nuevos, el plan devuelve una note `no_changes`.

## Diagnósticos asociados

Notes frecuentes:

- `dp_info_updated`
- `dp_outputs_updated`
- `dp_dags_updated`
- `dp_architecture_updated`
- `dp_additional_info_updated`
- `no_changes`

Warnings frecuentes:

- `missing_dp_info_block`
- `missing_dp_outputs_block`
- `missing_dp_dags_block`
- `missing_dp_architecture_block`
- `missing_dp_additional_info_block`
- `output_rows_not_found_for_update`
- `output_rows_not_found_for_delete`
- `dag_rows_not_found_for_update`
- `dag_rows_not_found_for_delete`
- `additional_info_assets_not_referenced`
- `additional_info_asset_refs_invalid`
- `additional_info_asset_keys_invalid`
- `additional_info_asset_keys_reserved`
- `additional_info_asset_refs_missing`

## Siguiente lectura

- [`../additional-info-assets.md`](../additional-info-assets.md)
- [`../diagnostics.md`](../diagnostics.md)
