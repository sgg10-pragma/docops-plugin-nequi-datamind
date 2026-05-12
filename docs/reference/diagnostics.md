# Diagnostics

Esta página agrupa notes y warnings producidos por el plugin.

## Cómo leerlos

- `notes`: explican decisiones válidas del plan o cambios efectivos aplicados
- `warnings`: indican resultados parciales, omisiones o inputs inconsistentes

## Notes

| Código | Dónde aparece | Significado |
|---|---|---|
| `inventory_seeded` | `create_tribe` | La nueva tribu se crea con filas iniciales de inventario |
| `documentation_link_omitted` | resolución de links en `create_dp` | No se pudo construir link porque la estrategia pedía path explícito y no se envió |
| `documentation_link_derived_from_path` | resolución de links en `create_dp` | El link del inventario se derivó desde el path de la página hija |
| `documentation_link_derived_from_remote_url` | resolución de links en `create_dp` | El link del inventario se derivó reescribiendo `remote_url` de la tribu |
| `documentation_link_fell_back_to_path` | resolución de links en `create_dp` | No había `remote_url`, así que se hizo fallback al path derivado |
| `dp_info_updated` | `update_dp` | El bloque `dp-info` cambió |
| `dp_outputs_updated` | `update_dp` | La tabla `dp-outputs` cambió |
| `dp_dags_updated` | `update_dp` | La tabla `dp-dags-docs` cambió |
| `dp_architecture_updated` | `update_dp` | El asset de arquitectura se actualizó |
| `dp_additional_info_updated` | `update_dp` | El bloque `dp-additional-info` y/o sus assets cambiaron |
| `no_changes` | `update_dp` | No hubo cambios efectivos de markdown ni assets nuevos |

## Warnings de alias y links

| Código | Significado | Acción sugerida |
|---|---|---|
| `missing_tribe_parent_alias` | `create_tribe` no recibió alias padre ni default | enviar `parent_alias` o configurar `default_tribe_parent_alias` |
| `missing_parent_path` | no se pudo derivar el path hijo desde la página padre | asegurar `ref.locator.path` en el documento padre |

## Warnings de inventario y creación de DP

| Código | Significado | Acción sugerida |
|---|---|---|
| `missing_dp_architecture_asset` | `create_dp` no recibió diagrama de arquitectura ni default configurado | enviar `page.assets.arch_diagram` o definir `default_dp_assets.arch_diagram` |
| `missing_inventory_block` | la página de tribu no tenía el bloque `inventory` y no pudo actualizarse | crear el bloque o usar modo no estricto |
| `inventory_parse_failed` | el bloque `inventory` existe pero no pudo parsearse | corregir manualmente la tabla y reintentar |
| `duplicate_inventory_rows_replaced` | había múltiples filas para el mismo Data Product y se consolidaron | revisar el inventario por duplicados previos |

## Warnings de managed blocks en `update_dp`

| Código | Significado | Acción sugerida |
|---|---|---|
| `missing_dp_info_block` | falta el bloque `dp-info` | restaurar el bloque en la página |
| `missing_dp_outputs_block` | falta el bloque `dp-outputs` | restaurar el bloque en la página |
| `missing_dp_dags_block` | falta el bloque `dp-dags-docs` | restaurar el bloque en la página |
| `missing_dp_architecture_block` | falta el bloque `dp-architecture` y el modo estricto impidió crearlo | restaurar el bloque o usar modo no estricto |
| `missing_dp_additional_info_block` | falta el bloque `dp-additional-info` y el modo estricto impidió crearlo | restaurar el bloque o usar modo no estricto |

## Warnings de patch tabular

| Código | Significado | Acción sugerida |
|---|---|---|
| `output_rows_not_found_for_update` | alguna fila de outputs a actualizar no existía | revisar claves `(schema, table_name)` |
| `output_rows_not_found_for_delete` | alguna fila de outputs a borrar no existía | revisar claves `(schema, table_name)` |
| `dag_rows_not_found_for_update` | alguna fila de DAGs a actualizar no existía | revisar `name` |
| `dag_rows_not_found_for_delete` | alguna fila de DAGs a borrar no existía | revisar `name` |

## Warnings de `additional_info` y assets

| Código | Significado | Acción sugerida |
|---|---|---|
| `additional_info_assets_not_referenced` | hay assets declarados en `additional_info.assets` que no aparecen en imágenes del markdown | eliminar declaraciones innecesarias o referenciarlas con `asset://key` |
| `additional_info_asset_refs_invalid` | el markdown usa keys inválidas en `asset://...` | usar el patrón `[a-z0-9][a-z0-9._-]*` |
| `additional_info_asset_keys_invalid` | una key declarada en `additional_info.assets` es inválida | corregir la key declarada |
| `additional_info_asset_keys_reserved` | se intentó declarar una key reservada como `arch_diagram` en `additional_info.assets` | mover ese asset a `page.assets` o `patch.assets` |
| `additional_info_asset_refs_missing` | el markdown referencia una key que no fue declarada y tampoco existe en la página | declarar la key o dejar de referenciarla |

## Recomendación práctica

Si estás automatizando con agentes, trata los warnings de assets en `additional_info` como señales de contrato incorrecto del input, no como ruido menor.

## Siguiente lectura

- [`additional-info-assets.md`](additional-info-assets.md)
- [`commands/create-dp.md`](commands/create-dp.md)
- [`commands/update-dp.md`](commands/update-dp.md)
