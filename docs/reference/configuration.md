# Configuración

La configuración del plugin está definida por `DataProductsConfig`.

## Filosofía

La mayoría de campos tienen defaults útiles. Eso permite arrancar con configuración mínima y luego personalizar solo lo necesario.

## Tabla de campos

| Campo | Tipo | Default | Impacto |
|---|---|---|---|
| `tribe_template_path` | `str` | `resources/templates/dataproducts-new-tribe-page.jinja` | Template usado para `create_tribe` |
| `dp_template_path` | `str` | `resources/templates/dataproducts-new-dp-page.jinja` | Template usado para `create_dp` |
| `inventory_block_name` | `str` | `inventory` | Nombre del bloque managed de inventario |
| `dp_info_block_name` | `str` | `dp-info` | Nombre del bloque principal de info |
| `dp_outputs_block_name` | `str` | `dp-outputs` | Nombre del bloque de outputs |
| `dp_dags_block_name` | `str` | `dp-dags-docs` | Nombre del bloque de DAGs |
| `dp_architecture_block_name` | `str` | `dp-architecture` | Nombre del bloque de arquitectura |
| `dp_additional_info_block_name` | `str` | `dp-additional-info` | Nombre del bloque de información adicional |
| `default_tribe_parent_alias` | `str \| None` | `None` | Alias padre usado por `create_tribe` cuando el comando no lo trae |
| `default_documentation_link_label` | `str` | `Ver Documentación` | Label por defecto del link en el inventario |
| `default_link_strategy` | `LinkStrategy` | `parent_remote_url` | Estrategia de derivación de links en `create_dp` |
| `strict_managed_blocks` | `bool` | `true` | Controla si ciertos bloques faltantes se pueden crear o solo advertir |
| `asset_policy` | `AssetPolicy` | `AssetPolicy()` | Política usada por el host para resolver sources locales |
| `default_dp_assets` | `DataProductPageAssets` | vacío | Assets por defecto para `create_dp` |

## Campos más importantes

### `strict_managed_blocks`

Es el campo con más impacto funcional.

Efectos reales hoy:

- `create_dp`
  - si falta `inventory` y el modo es estricto, se crea la página hija pero no se actualiza el inventario
  - si no es estricto, el bloque `inventory` se puede anexar
- `update_dp`
  - si falta `dp-architecture` y el modo es estricto, se emite warning
  - si no es estricto, el bloque `dp-architecture` se anexa
  - si falta `dp-additional-info` y el modo es estricto, se emite warning
  - si no es estricto, el bloque `dp-additional-info` se puede anexar

No todos los bloques se auto crean hoy. `dp-info`, `dp-outputs` y `dp-dags-docs` siguen omitiéndose con warning si faltan.

### `default_link_strategy`

Opciones soportadas:

- `explicit_path`
- `parent_remote_url`
- `derived_child_path`

Se usa cuando `create_dp.documentation_path` no viene explícito.

### `default_dp_assets`

Actualmente solo soporta:

- `arch_diagram`

Esto permite declarar un asset de arquitectura por defecto para `create_dp` sin repetirlo en cada comando.

Si ese asset por defecto se define con `overridable: false`, un `create_dp` no puede reemplazarlo desde `command.page.assets.arch_diagram`.

## Ejemplo mínimo

```yaml
plugin_config: {}
```

## Ejemplo explícito

```yaml
plugin_config:
  tribe_template_path: resources/templates/dataproducts-new-tribe-page.jinja
  dp_template_path: resources/templates/dataproducts-new-dp-page.jinja
  inventory_block_name: inventory
  dp_info_block_name: dp-info
  dp_outputs_block_name: dp-outputs
  dp_dags_block_name: dp-dags-docs
  dp_architecture_block_name: dp-architecture
  dp_additional_info_block_name: dp-additional-info
  default_tribe_parent_alias: docs_root
  default_documentation_link_label: Ver Documentación
  default_link_strategy: parent_remote_url
  strict_managed_blocks: true
```

## Validación

La configuración es estricta:

- campos extra no declarados se rechazan
- tipos inválidos se rechazan

## Siguiente lectura

- [`commands/create-tribe.md`](commands/create-tribe.md)
- [`commands/create-dp.md`](commands/create-dp.md)
- [`commands/update-dp.md`](commands/update-dp.md)
