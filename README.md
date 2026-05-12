# wikiops-plugin-nequi-datamind

Plugin de WikiOps para automatizar la documentación de DataMind en Nequi.

El plugin trabaja sobre páginas Markdown y bloques managed para:

- crear páginas de tribu con inventario inicial
- crear páginas hijas de Data Product y registrar su fila en el inventario central
- actualizar secciones managed de una página de Data Product existente
- subir assets declarados explícitamente para arquitectura y `additional_info`

## Qué resuelve

El plugin estandariza tres flujos:

1. `create_tribe`
   Crea una página de tribu con su tabla `inventory`.
2. `create_dp`
   Crea una página hija de Data Product, sube el diagrama de arquitectura y actualiza el inventario de la tribu.
3. `update_dp`
   Aplica parches sobre bloques managed ya existentes, incluyendo `dp-info`, `dp-outputs`, `dp-dags-docs`, `dp-architecture` y `dp-additional-info`.

## Requisitos

- Python `>=3.10,<4.0`
- Poetry
- `wikiops-sdk >=1.1.0,<2.0.0`

## Instalación

### Desarrollo local

```bash
poetry install
```

### Desde el repositorio privado

La opción recomendada es usar acceso SSH ya configurado para GitHub.

Con `pip`:

```bash
python -m pip install \
  "wikiops-plugin-nequi-datamind @ git+ssh://git@github.com/segrand_nequi/wikiops-plugin-nequi-datamind.git@main"
```

Con Poetry 2 en `pyproject.toml`:

```toml
[project]
dependencies = [
  "wikiops-plugin-nequi-datamind @ git+ssh://git@github.com/segrand_nequi/wikiops-plugin-nequi-datamind.git@main",
]
```

Luego instala las dependencias:

```bash
poetry install
```

Si prefieres agregarlo por comando:

```bash
poetry add "git+ssh://git@github.com/segrand_nequi/wikiops-plugin-nequi-datamind.git#main"
```

Notas:

- reemplaza `main` por un tag o commit si quieres una instalación reproducible
- si tu entorno no usa SSH, configura credenciales Git para GitHub y cambia la URL a `git+https://...`

El paquete expone el entrypoint de WikiOps:

```toml
[project.entry-points."wikiops.plugins"]
"nequi.datamind" = "nequi_datamind:NequiDataMindPlugin"
```

## Uso mínimo

### Configuración mínima

```yaml
plugin_config:
  strict_managed_blocks: true
```

### Input mínimo para `create_tribe`

```yaml
command:
  type: create_tribe
  tribe_name: Core
  parent_alias: docs_root
```

### Input mínimo para `create_dp`

```yaml
command:
  type: create_dp
  tribe_page_alias: core_tribe
  status: "🟢Activo"
  platform: MESH
  page:
    name: modelo de comisiones
    service_id: NE001
    github_link: https://github.com/nequi/modelo-comisiones
    info:
      description: Modelo que calcula comisiones.
      frequency: Diario
      execution_date: Todos los dias
      execution_time: 02:00 AM
      sources: []
      components: []
      developer: Data Mind
    assets:
      arch_diagram:
        source:
          kind: local_file
          path: ./trusted-assets/modelo-comisiones-arquitectura.png
          relative_to: input_dir
        media_type: image/png
```

### Input mínimo para `update_dp`

```yaml
command:
  type: update_dp
  dp_page_alias: commissions_dp
  patch:
    info:
      frequency: Semanal
```

## Assets y `additional_info`

`additional_info` acepta markdown libre y puede referenciar imágenes con `asset://key`.

Ejemplo:

```yaml
additional_info:
  markdown_content: |-
    ## Evidencias
    ![Flujo principal](asset://main-flow)
  assets:
    main-flow:
      source:
        kind: local_file
        path: ./trusted-assets/main-flow.png
        relative_to: input_dir
      media_type: image/png
```

Reglas importantes:

- solo se suben los assets realmente referenciados por imágenes en el markdown
- assets declarados y no referenciados generan warning y no se suben
- referencias faltantes o inválidas bloquean la parte de `additional_info`
- `arch_diagram` es una key reservada para `page.assets` o `patch.assets`

## Recursos incluidos

El paquete incluye:

- templates en `src/nequi_datamind/resources/templates/`
- ejemplos en `src/nequi_datamind/resources/examples/`

Ejemplos disponibles:

- `src/nequi_datamind/resources/examples/create_tribe_input.yaml`
- `src/nequi_datamind/resources/examples/create_dp_input.yaml`
- `src/nequi_datamind/resources/examples/update_dp_input.yaml`

## Tests

```bash
poetry run pytest -q
```

## Documentación detallada

- Guía principal: [`docs/index.md`](docs/index.md)
- Inicio rápido: [`docs/quickstart.md`](docs/quickstart.md)
- Adaptación de inputs: [`docs/concepts/input-adaptation.md`](docs/concepts/input-adaptation.md)
- Referencia de comandos: [`docs/reference/commands/create-dp.md`](docs/reference/commands/create-dp.md)
- Assets en `additional_info`: [`docs/reference/additional-info-assets.md`](docs/reference/additional-info-assets.md)
