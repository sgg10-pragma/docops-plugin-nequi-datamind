# Templates Y Resources

El plugin empaqueta recursos internos para que pueda funcionar sin depender de archivos externos del repositorio del usuario.

## Qué recursos incluye hoy

### Templates

- `resources/templates/datamind-new-tribe-page.jinja`
- `resources/templates/datamind-new-dp-page.jinja`

### Ejemplos

- `resources/examples/create_tribe_input.yaml`
- `resources/examples/create_dp_input.yaml`
- `resources/examples/update_dp_input.yaml`

## Cómo se cargan

La clase `PackageResourceProvider` usa `importlib.resources` para resolver archivos desde el paquete `nequi_datamind`.

Eso permite:

- verificar existencia con `has(...)`
- leer texto con `read_text(...)`
- leer bytes con `read_bytes(...)`
- listar recursos con `list(...)`

## Restricciones de paths

Los paths de resources deben ser relativos.

No se permite:

- paths absolutos
- navegar hacia arriba con `..`

## Templates por defecto

La configuración apunta por defecto a:

- `resources/templates/datamind-new-tribe-page.jinja`
- `resources/templates/datamind-new-dp-page.jinja`

Eso significa que normalmente no necesitas cambiar nada para arrancar.

## Qué renderiza cada template

### `datamind-new-tribe-page.jinja`

Renderiza:

- título de tribu
- célula
- propósito
- tabla de referencia
- bloque managed `inventory`

### `datamind-new-dp-page.jinja`

Renderiza:

- cabecera visual del Data Product
- badges de estado, service ID y GitHub
- bloque `dp-info`
- bloque `dp-additional-info`
- bloque `dp-outputs`
- bloque `dp-architecture`
- bloque `dp-dags-docs`

## Recomendaciones si cambias templates

- mantén los nombres de bloques managed coherentes con la configuración
- no elimines delimitadores `<!-- managed:... -->` si esperas que el plugin siga controlando esas secciones
- si cambias nombres de bloques en templates, actualiza también `NequiDataMindConfig`

## Links útiles

- [`../../src/nequi_datamind/resources/templates/datamind-new-tribe-page.jinja`](../../src/nequi_datamind/resources/templates/datamind-new-tribe-page.jinja)
- [`../../src/nequi_datamind/resources/templates/datamind-new-dp-page.jinja`](../../src/nequi_datamind/resources/templates/datamind-new-dp-page.jinja)
- [`../../src/nequi_datamind/resources/examples/create_tribe_input.yaml`](../../src/nequi_datamind/resources/examples/create_tribe_input.yaml)
- [`../../src/nequi_datamind/resources/examples/create_dp_input.yaml`](../../src/nequi_datamind/resources/examples/create_dp_input.yaml)
- [`../../src/nequi_datamind/resources/examples/update_dp_input.yaml`](../../src/nequi_datamind/resources/examples/update_dp_input.yaml)
