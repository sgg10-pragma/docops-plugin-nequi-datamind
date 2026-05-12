# Assets En `additional_info`

Esta página documenta en profundidad el soporte de imágenes dentro de `additional_info`.

## Objetivo

`additional_info` es markdown libre, pero el flujo de assets es explícito y controlado.

El contrato soportado hoy es:

1. declaras assets en el input
2. los referencias con `asset://key`
3. el plugin valida esas referencias
4. el plugin sube solo los assets realmente usados por imágenes

## Qué parte del input se usa

### En `create_dp`

```yaml
page:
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

### En `update_dp`

```yaml
patch:
  additional_info:
    markdown_content: |-
      ## Evidencia del cambio
      ![Backfill](asset://backfill-report)
    assets:
      backfill-report:
        source:
          kind: local_file
          path: ./trusted-assets/backfill-report.png
          relative_to: input_dir
        media_type: image/png
```

## Sintaxis soportada para referencias

El helper de assets inspecciona solo imágenes, no links arbitrarios.

### Soportado

Markdown image:

```md
![Flujo principal](asset://main-flow)
```

HTML image:

```html
<img src="asset://main-flow" alt="Flujo principal" />
```

### No se interpreta como asset de imagen

Link normal:

```md
[Archivo](asset://main-flow)
```

Tampoco se consideran válidas referencias dentro de:

- fenced code blocks
- inline code

Eso evita falsos positivos en ejemplos o snippets.

## Reglas de upload

### Solo se sube lo referenciado

Si declaras assets en `additional_info.assets` pero no los usas en imágenes del markdown, no se suben.

Se emite el warning:

- `additional_info_assets_not_referenced`

### Referencia faltante

Si el markdown contiene `asset://key` y esa key:

- no está declarada en `additional_info.assets`
- y tampoco ya está disponible en la página objetivo

se emite el warning bloqueante:

- `additional_info_asset_refs_missing`

### Keys inválidas

Patrón válido:

```text
[a-z0-9][a-z0-9._-]*
```

Si una key declarada o referenciada no coincide, se emite:

- `additional_info_asset_refs_invalid`
- `additional_info_asset_keys_invalid`

### Key reservada `arch_diagram`

`arch_diagram` no puede declararse dentro de `additional_info.assets` porque pertenece a los assets estructurados del Data Product.

Si se declara allí, se emite:

- `additional_info_asset_keys_reserved`

## Reutilización de `arch_diagram`

Sí puedes referenciar `asset://arch_diagram` dentro de `additional_info`.

Ejemplo:

```md
## Arquitectura vigente
![Arquitectura de referencia](asset://arch_diagram)
```

Eso funciona porque la key ya existe o está siendo subida por `page.assets.arch_diagram` o `patch.assets.arch_diagram`.

## Diferencia entre create y update

### `create_dp`

Assets ya disponibles para `additional_info`:

- `arch_diagram`

Assets nuevos:

- vienen de `page.additional_info.assets`

### `update_dp`

Assets ya disponibles para `additional_info`:

- keys ya presentes en imágenes del documento actual
- `arch_diagram` si viene en `patch.assets`

Assets nuevos:

- vienen de `patch.additional_info.assets`

## Qué pasa si el markdown no cambia pero sí el asset

`update_dp` soporta este caso.

Si solo cambia el asset y no el contenido del markdown, el plan aún puede devolver `PutAssetOperation` sin `UpdateDocumentOperation`.

## Ejemplo recomendado

```yaml
additional_info:
  markdown_content: |-
    ## Evidencias visuales
    ![Flujo principal](asset://main-flow)

    <img src="asset://quality-checks" alt="Panel de validaciones" />

    ## Referencia cruzada
    ![Arquitectura de referencia](asset://arch_diagram)
  assets:
    main-flow:
      source:
        kind: local_file
        path: ./trusted-assets/modelo-comisiones-main-flow.png
        relative_to: input_dir
      media_type: image/png
    quality-checks:
      source:
        kind: local_file
        path: ./trusted-assets/modelo-comisiones-quality-checks.png
        relative_to: input_dir
      media_type: image/png
```

## Anti-patrones

### Declarar assets no usados

```yaml
assets:
  unused-chart: ...
```

Sin `asset://unused-chart` en el markdown, no se sube.

### Usar una key sin declararla

```md
![Backfill](asset://backfill-report)
```

Si `backfill-report` no está declarada y tampoco existe ya en la página, se bloquea la parte de `additional_info`.

### Declarar `arch_diagram` dentro de `additional_info.assets`

Eso es inválido. Debe ir en `page.assets` o `patch.assets`.

## Resumen operativo

Si eres usuario o agente, la regla práctica es esta:

1. decide la key del asset
2. referencia esa key con `asset://key` dentro de una imagen
3. declara la misma key en `additional_info.assets`
4. usa `arch_diagram` solo como asset estructurado del Data Product

## Siguiente lectura

- [`commands/create-dp.md`](commands/create-dp.md)
- [`commands/update-dp.md`](commands/update-dp.md)
- [`diagnostics.md`](diagnostics.md)
