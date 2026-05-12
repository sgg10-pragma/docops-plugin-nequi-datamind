# Assets And `additional_info`

This is one of the highest-friction parts of the plugin.

## Structured asset: `arch_diagram`

This is the reserved architecture asset for the Data Product page.

Where it belongs:

- `command.page.assets.arch_diagram` in `create_dp`
- `command.patch.assets.arch_diagram` in `update_dp`

Do not put it under `additional_info.assets`.

## `additional_info`

`additional_info` is free-form markdown plus explicitly declared assets.

Pattern:

1. declare assets under `additional_info.assets`
2. reference them in markdown with `asset://key`
3. only referenced image assets get uploaded

## What counts as a reference

Supported:

- `![Alt](asset://key)`
- `<img src="asset://key" alt="..." />`

Not treated as asset refs:

- `[Link](asset://key)`
- fenced code blocks
- inline code

## Reserved key

`arch_diagram` is reserved.

It may be referenced from `additional_info`, but it must not be declared inside `additional_info.assets`.

## Common mistakes

- declare an asset but never reference it in an image
- reference `asset://key` without declaring the key
- use invalid keys that do not match `[a-z0-9][a-z0-9._-]*`
- place `arch_diagram` under `additional_info.assets`

## Agent guidance

When preparing `additional_info`:

1. decide the image keys first
2. place only image refs in the markdown
3. declare exactly those keys in `additional_info.assets`
4. if the markdown also wants the architecture image, reuse `asset://arch_diagram`

If the user says "usa esta imagen en la parte libre de la documentación", this reference file should guide the conversion into a valid plugin payload.
