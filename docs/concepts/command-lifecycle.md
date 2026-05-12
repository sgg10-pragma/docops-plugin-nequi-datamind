# Ciclo De Un Comando

Esta página describe cómo un input termina convertido en operaciones de WikiOps.

## Punto de entrada

La clase pública es `NequiDataMindPlugin` y vive en `src/nequi_datamind/plugin/entrypoint.py`.

El host de WikiOps usa dos métodos principales:

- `required_ref_aliases(plugin_config, input_data)`
- `plan(ctx)`

## Paso 1. Validación de configuración

`required_ref_aliases(...)` y `plan(...)` ejecutan primero:

- `validate_config(...)`
- `validate_input(...)`

Eso transforma payloads crudos en:

- `NequiDataMindConfig`
- `NequiDataMindInput`

Si el input no coincide con los modelos, la ejecución falla antes de planear operaciones.

## Paso 2. Discriminación por `command.type`

`NequiDataMindInput.command` usa un discriminador Pydantic basado en `type`.

Valores soportados:

- `create_tribe`
- `create_dp`
- `update_dp`

La resolución del plan ocurre en `plugin/plans/registry.py`.

## Paso 3. Resolución de aliases requeridos

Antes de planear, el host necesita saber qué refs o documentos debe resolver.

El plugin usa `resolve_required_ref_aliases(config, command)`.

Mapa actual:

| Comando | Aliases requeridos |
|---|---|
| `create_tribe` | `parent_alias` o `default_tribe_parent_alias` |
| `create_dp` | `tribe_page_alias` |
| `update_dp` | `dp_page_alias` |

## Paso 4. Construcción del `ExecutionContext`

Una vez resueltos esos aliases, el host llama `plan(ctx)` con un `ExecutionContext` que ya contiene:

- `ctx.refs`
- `ctx.documents`
- `ctx.plugin_config`
- `ctx.input_data`

## Paso 5. Selección del plan

`build_changeset(...)` en `plugin/plans/registry.py` selecciona un módulo específico:

- `plugin/plans/create_tribe.py`
- `plugin/plans/create_dp.py`
- `plugin/plans/update_dp.py`

Cada plan conoce:

- qué documentos necesita
- qué validaciones adicionales aplicar
- qué operaciones devolver

## Paso 6. Preparación de contenido y operaciones

### `create_tribe`

Hace lo siguiente:

1. resuelve la página padre desde un alias
2. renderiza el template de tribu
3. devuelve un `CreateChildDocumentOperation`

### `create_dp`

Hace lo siguiente:

1. obtiene la página de tribu
2. resuelve el asset de arquitectura
3. valida assets explícitos de `additional_info`
4. renderiza la página hija de Data Product
5. genera un `CreateChildDocumentOperation`
6. intenta actualizar la tabla `inventory` de la tribu
7. devuelve operaciones y warnings/notes según el resultado

### `update_dp`

Hace lo siguiente en este orden:

1. aplica patch sobre `dp-info`
2. aplica patch sobre `dp-outputs`
3. aplica patch sobre `dp-dags-docs`
4. actualiza `arch_diagram` y el bloque `dp-architecture`
5. aplica patch sobre `dp-additional-info` y sus assets declarados
6. devuelve `UpdateDocumentOperation`, `PutAssetOperation` o solo warnings/notes, según corresponda

## Paso 7. Resultado final

Todos los planes devuelven un `ChangeSet`.

Ese objeto puede contener:

- `operations`
- `warnings`
- `notes`

## Diferencia entre warnings y notes

### Notes

Se usan para explicar decisiones válidas del plan.

Ejemplos:

- `inventory_seeded`
- `documentation_link_derived_from_remote_url`
- `dp_info_updated`
- `dp_additional_info_updated`

### Warnings

Se usan cuando la operación no puede completarse totalmente o el input tiene un problema no fatal para todo el plan.

Ejemplos:

- `missing_inventory_block`
- `inventory_parse_failed`
- `missing_dp_additional_info_block`
- `additional_info_asset_refs_missing`

## Comportamientos parciales importantes

El plugin no siempre falla completo cuando algo falta.

Ejemplos:

- `create_dp` puede crear la página hija aunque no logre actualizar el inventario central.
- `update_dp` puede subir un asset aunque no haya cambios efectivos de markdown.
- `additional_info` puede emitir warnings por assets no referenciados y seguir adelante.

## Siguiente lectura

- [`managed-blocks.md`](managed-blocks.md)
- [`input-adaptation.md`](input-adaptation.md)
