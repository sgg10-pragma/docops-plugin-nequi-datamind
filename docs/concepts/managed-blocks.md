# Managed Blocks

El plugin opera sobre secciones delimitadas por comentarios especiales de Markdown.

## Formato

El patrón general es:

```md
<!-- managed:<nombre>:start -->
... contenido administrado ...
<!-- managed:<nombre>:end -->
```

También puede incluir atributos en el marcador de inicio:

```md
<!-- managed:inventory:start format=table -->
... contenido ...
<!-- managed:inventory:end -->
```

## Qué hace el parser

El parser extrae cada bloque con:

- `name`
- `body`
- `start_marker`
- `end_marker`
- `attributes`
- `span_start`
- `span_end`

Eso permite reemplazar contenido sin perder el marcador original.

## Bloques usados por el plugin

### En páginas de tribu

- `inventory`

### En páginas de Data Product

- `dp-info`
- `dp-additional-info`
- `dp-outputs`
- `dp-architecture`
- `dp-dags-docs`

## Defaults de nombres

Los nombres vienen de `NequiDataMindConfig`.

Defaults actuales:

| Campo de config | Default |
|---|---|
| `inventory_block_name` | `inventory` |
| `dp_info_block_name` | `dp-info` |
| `dp_outputs_block_name` | `dp-outputs` |
| `dp_dags_block_name` | `dp-dags-docs` |
| `dp_architecture_block_name` | `dp-architecture` |
| `dp_additional_info_block_name` | `dp-additional-info` |

## Qué bloques se auto crean y cuáles no

Este punto es importante porque no todos los bloques se comportan igual.

### `inventory`

En `create_dp`:

- si existe, se actualiza
- si no existe y `strict_managed_blocks=true`, se emite warning y no se actualiza inventario
- si no existe y `strict_managed_blocks=false`, se puede anexar

### `dp-architecture`

En `update_dp`:

- si existe, se reemplaza
- si no existe y `strict_managed_blocks=true`, se emite warning
- si no existe y `strict_managed_blocks=false`, se anexa

### `dp-additional-info`

En `update_dp`:

- si existe, se reemplaza
- si no existe y `strict_managed_blocks=true`, se emite warning
- si no existe y `strict_managed_blocks=false`, se anexa si el contenido resultante no está vacío

### `dp-info`, `dp-outputs` y `dp-dags-docs`

En `update_dp`:

- si existen, se actualizan
- si no existen, se emite warning y se omiten

No se auto crean hoy, incluso cuando `strict_managed_blocks=false`.

## Qué garantiza el reemplazo

Cuando un bloque ya existe, el plugin intenta preservar:

- el nombre del bloque
- los atributos del marcador inicial
- la posición estructural del bloque en el documento

## Qué se parsea por tipo de bloque

| Bloque | Representación |
|---|---|
| `inventory` | lista de `InventoryRow` |
| `dp-info` | `DataProductInfo` |
| `dp-additional-info` | `str` |
| `dp-outputs` | lista de `DataProductOutput` |
| `dp-dags-docs` | lista de `DataProductDagRow` |

## Recomendación operativa

Si vas a editar páginas manualmente, no cambies los nombres de los bloques managed ni elimines sus comentarios delimitadores si quieres que el plugin siga controlándolos.

## Siguiente lectura

- [`input-adaptation.md`](input-adaptation.md)
- [`../reference/configuration.md`](../reference/configuration.md)
