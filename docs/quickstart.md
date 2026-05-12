# Quickstart

Esta guía cubre el camino mínimo para trabajar con el plugin.

## 1. Instalar dependencias

```bash
poetry install
```

## 2. Entender el entrypoint

El paquete registra este plugin para WikiOps:

```toml
[project.entry-points."wikiops.plugins"]
"nequi.datamind" = "nequi_datamind:NequiDataMindPlugin"
```

La clase pública expuesta es `NequiDataMindPlugin`.

## 3. Conocer la configuración por defecto

La configuración mínima puede ser vacía porque `NequiDataMindConfig` ya define defaults razonables.

Ejemplo:

```yaml
plugin_config: {}
```

Si quieres ser explícito:

```yaml
plugin_config:
  strict_managed_blocks: true
  default_link_strategy: parent_remote_url
  default_documentation_link_label: Ver Documentación
```

## 4. Crear una página de tribu

Input mínimo:

```yaml
command:
  type: create_tribe
  tribe_name: Core
  parent_alias: docs_root
```

Qué produce:

- una operación `CreateChildDocumentOperation`
- una página con el bloque managed `inventory`

Ejemplo completo:

- [`../src/nequi_datamind/resources/examples/create_tribe_input.yaml`](../src/nequi_datamind/resources/examples/create_tribe_input.yaml)

## 5. Crear una página de Data Product

Input mínimo conceptual:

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

Qué produce:

- un `PutAssetOperation` para `arch_diagram`
- un `CreateChildDocumentOperation` para la nueva página hija
- un `UpdateDocumentOperation` sobre el inventario de la tribu cuando el bloque `inventory` puede actualizarse

Ejemplo completo:

- [`../src/nequi_datamind/resources/examples/create_dp_input.yaml`](../src/nequi_datamind/resources/examples/create_dp_input.yaml)

## 6. Actualizar una página de Data Product

Ejemplo mínimo:

```yaml
command:
  type: update_dp
  dp_page_alias: commissions_dp
  patch:
    info:
      frequency: Semanal
```

Qué puede actualizar:

- `info`
- `outputs`
- `dags`
- `assets.arch_diagram`
- `additional_info`

Ejemplo completo:

- [`../src/nequi_datamind/resources/examples/update_dp_input.yaml`](../src/nequi_datamind/resources/examples/update_dp_input.yaml)

## 7. Usar imágenes dentro de `additional_info`

`additional_info` es markdown libre, pero los assets no se descubren automáticamente desde rutas locales. El flujo soportado es explícito:

1. declaras el asset en `additional_info.assets`
2. lo referencias dentro del markdown con `asset://key`
3. el plugin sube solo los assets efectivamente referenciados por imágenes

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

## 8. Ejecutar tests

```bash
poetry run pytest -q
```

## 9. Siguiente paso

Si ya entendiste el flujo mínimo, la siguiente lectura recomendada es:

- [`concepts/input-adaptation.md`](concepts/input-adaptation.md)
- [`reference/commands/create-dp.md`](reference/commands/create-dp.md)
- [`reference/additional-info-assets.md`](reference/additional-info-assets.md)
