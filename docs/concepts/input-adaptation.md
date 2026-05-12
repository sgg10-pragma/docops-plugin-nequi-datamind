# Adaptación De Inputs

Esta es la guía más importante si necesitas construir payloads correctos o entender cómo se transforman en operaciones reales.

## Idea general

El plugin no consume YAML de forma ad hoc. El flujo es tipado y sigue estas etapas:

1. el host entrega un objeto crudo
2. Pydantic lo valida contra `NequiDataMindInput`
3. `command.type` selecciona el subtipo correcto de comando
4. el plugin delega al plan correspondiente
5. el plan adapta el comando a modelos, markdown y operaciones WikiOps

## Capa 1. Validación estructural

El modelo raíz es:

```yaml
command:
  type: ...
  ...
```

Ese payload se valida contra `NequiDataMindInput`.

Reglas relevantes:

- el campo `command` es obligatorio
- `command.type` es obligatorio
- los modelos usan validación estricta y rechazan campos extra no declarados

## Capa 2. Discriminación por comando

`CommandModel` es una unión discriminada por `type`.

Mapa actual:

| `command.type` | Modelo |
|---|---|
| `create_tribe` | `CreateTribeCommand` |
| `create_dp` | `CreateDpCommand` |
| `update_dp` | `UpdateDpCommand` |

## Capa 3. Resolución del plan

El registry del plugin usa el mismo `command.type` para resolver el plan.

Mapa actual:

| `command.type` | Plan |
|---|---|
| `create_tribe` | `plugin/plans/create_tribe.py` |
| `create_dp` | `plugin/plans/create_dp.py` |
| `update_dp` | `plugin/plans/update_dp.py` |

## Capa 4. Adaptación del input a resultados reales

### `create_tribe`

Input principal:

```yaml
command:
  type: create_tribe
  tribe_name: Core
  parent_alias: docs_root
  cell_name: Data Mind
  purpose: ...
  inventory: [...]
```

Adaptación:

| Campo | Se convierte en |
|---|---|
| `tribe_name` | título de la página hija |
| `parent_alias` | alias requerido para resolver la página padre |
| `cell_name` | campo visible en el template de tribu |
| `purpose` | texto narrativo de la página |
| `inventory` | tabla managed `inventory` renderizada en el template |

Resultado típico:

- `CreateChildDocumentOperation`

### `create_dp`

Input principal:

```yaml
command:
  type: create_dp
  tribe_page_alias: core_tribe
  status: "🟢Activo"
  platform: MESH
  child_title: Modelo de Comisiones
  documentation_path: null
  documentation_link_label: null
  link_strategy: parent_remote_url
  page: ...
```

Adaptación:

| Campo | Se convierte en |
|---|---|
| `tribe_page_alias` | alias requerido para cargar la página de tribu |
| `status` | valor de la fila nueva en `inventory` |
| `platform` | valor de la fila nueva en `inventory` |
| `child_title` | título de la página hija si está presente |
| `inventory_name` | nombre de la fila del inventario si difiere del título/nombre |
| `documentation_path` | target explícito del link en inventario |
| `documentation_link_label` | label del link en inventario |
| `link_strategy` | regla de derivación del link si `documentation_path` no viene |
| `page` | contenido inicial de la página hija |

### `create_dp.page`

`page` es un `DataProductPageCreate`.

Mapa:

| Campo | Uso |
|---|---|
| `name` | nombre visible de la página |
| `service_id` | badge de Service ID |
| `github_link` | badge/enlace al repositorio |
| `info` | bloque managed `dp-info` |
| `outputs` | bloque managed `dp-outputs` |
| `dags` | bloque managed `dp-dags-docs` |
| `assets.arch_diagram` | asset obligatorio para `dp-architecture` |
| `additional_info.markdown_content` | bloque managed `dp-additional-info` |
| `additional_info.assets` | assets explícitos referenciables desde `asset://key` |

### `create_dp.page.info`

Se renderiza como el bloque `dp-info`.

Campos:

- `description`
- `frequency`
- `execution_date`
- `execution_time`
- `sources`
- `components`
- `developer`

### `create_dp.page.outputs`

Se renderiza como la tabla `dp-outputs`.

Importante:

- externamente se usa el campo `schema`
- internamente el modelo usa `schema_name`

### `create_dp.page.dags`

Se renderiza como la tabla `dp-dags-docs`.

Cada fila requiere:

- `name`
- `documentation_link`
- `lifespan_link`

### `create_dp.page.assets`

Hoy solo existe un asset estructurado en esta sección:

- `arch_diagram`

Ese asset se usa para:

- crear un `PutAssetOperation`
- dejar operativo el bloque `dp-architecture`

### `create_dp.page.additional_info`

Esta sección se adapta en dos partes.

#### `markdown_content`

Se escribe tal cual en el bloque `dp-additional-info`, salvo normalización básica de bordes.

#### `assets`

No se incrustan automáticamente desde rutas locales. El contrato es explícito:

1. declaras assets por key
2. referencias esas keys dentro del markdown con `asset://key`
3. el plugin sube solo las keys realmente usadas en imágenes

## `update_dp`

Input principal:

```yaml
command:
  type: update_dp
  dp_page_alias: commissions_dp
  patch: ...
```

Adaptación:

| Campo | Se convierte en |
|---|---|
| `dp_page_alias` | alias requerido para cargar el documento a actualizar |
| `patch.info` | merge sobre `dp-info` |
| `patch.outputs` | patch tabular sobre `dp-outputs` |
| `patch.dags` | patch tabular sobre `dp-dags-docs` |
| `patch.assets.arch_diagram` | refresh del asset de arquitectura |
| `patch.additional_info.markdown_content` | merge sobre `dp-additional-info` |
| `patch.additional_info.assets` | uploads explícitos para assets referenciados en esa sección |

## Semántica de patch

### `patch.info`

Es un merge parcial.

Reglas:

- campo ausente: no cambia
- campo presente con valor: reemplaza
- campo presente con `null`: limpia al valor vacío correspondiente

### `patch.outputs`

Orden de aplicación:

1. `replace_all`
2. `delete`
3. `update`
4. `append`

Clave de matching:

- `(schema, table_name)`

### `patch.dags`

Orden de aplicación:

1. `replace_all`
2. `delete`
3. `update`
4. `append`

Clave de matching:

- `name`

### `patch.additional_info`

Reglas:

- `markdown_content` ausente: conserva el contenido actual
- `markdown_content` presente con texto: reemplaza el contenido libre resultante
- `markdown_content: null`: limpia a string vacío
- `assets`: no modifica el markdown; solo declara uploads posibles para refs `asset://key`

## De input a `ChangeSet`

### Operaciones posibles por comando

| Comando | Operaciones posibles |
|---|---|
| `create_tribe` | `CreateChildDocumentOperation` |
| `create_dp` | `PutAssetOperation`, `CreateChildDocumentOperation`, `UpdateDocumentOperation` |
| `update_dp` | `PutAssetOperation`, `UpdateDocumentOperation` |

## Warnings y notes durante la adaptación

La adaptación del input puede producir:

- notes por decisiones válidas del plan
- warnings por resultados parciales o inputs inconsistentes

Ejemplos:

- assets declarados pero no referenciados en `additional_info`
- links derivados desde `remote_url`
- inventario faltante o imposible de parsear
- bloque `dp-additional-info` ausente en modo estricto

## Recomendaciones para construir inputs correctos

- usa siempre `type` correcto en `command`
- si vas a crear un Data Product, declara `arch_diagram`
- si usas imágenes en `additional_info`, usa `asset://key` y declara la key en `assets`
- no declares `arch_diagram` dentro de `additional_info.assets`
- usa `schema` en YAML para outputs, no `schema_name`

## Siguiente lectura

- [`../reference/commands/create-dp.md`](../reference/commands/create-dp.md)
- [`../reference/commands/update-dp.md`](../reference/commands/update-dp.md)
- [`../reference/additional-info-assets.md`](../reference/additional-info-assets.md)
