# Comando `create_tribe`

## Propósito

Crea una nueva página de tribu y renderiza el bloque managed `inventory` con filas opcionales iniciales.

## Shape del input

```yaml
command:
  type: create_tribe
  tribe_name: Core
  parent_alias: docs_root
  cell_name: Data Mind
  purpose: >-
    Texto libre que describe el propósito de la página.
  inventory:
    - name: modelo de comisiones
      status: "🟢Activo"
      platform: MESH
      description: Modelo que calcula las comisiones generadas por transaccion.
      frequency: Diario
      execution_date: Todos los dias
      execution_time: 02:00 AM
      service_id: NE001
      documentation_link:
        label: Ver Documentación
        target: https://example.test/wiki/comisiones
```

## Campos

| Campo | Requerido | Descripción |
|---|---|---|
| `type` | sí | Debe ser `create_tribe` |
| `tribe_name` | sí | Título de la página hija |
| `parent_alias` | no | Alias de la página padre |
| `cell_name` | no | Campo visible en la página |
| `purpose` | no | Texto narrativo principal |
| `inventory` | no | Filas iniciales del inventario |

## Resolución de `parent_alias`

Orden de prioridad:

1. `command.parent_alias`
2. `plugin_config.default_tribe_parent_alias`

Si no se logra resolver, el plan no crea operaciones y devuelve el warning `missing_tribe_parent_alias`.

## Resultado esperado

Normalmente devuelve:

- `CreateChildDocumentOperation`

Puede incluir la note:

- `inventory_seeded` si el comando trae filas iniciales

## Qué renderiza

La página usa el template:

- `resources/templates/dataproducts-new-tribe-page.jinja`

Y siempre deja un bloque managed `inventory` listo para futuras actualizaciones desde `create_dp`.

## Ejemplo real

- [`../../../src/data_products/resources/examples/create_tribe_input.yaml`](../../../src/data_products/resources/examples/create_tribe_input.yaml)

## Casos importantes

### Sin inventario inicial

Es válido. El template deja la estructura de tabla para futuras inserciones.

### Con inventario inicial

El inventario se renderiza completo al momento de crear la página.

## Diagnósticos asociados

- warning: `missing_tribe_parent_alias`
- note: `inventory_seeded`

## Siguiente lectura

- [`create-dp.md`](create-dp.md)
- [`../configuration.md`](../configuration.md)
