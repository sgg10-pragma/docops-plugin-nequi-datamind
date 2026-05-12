# Configuration Reference

This file summarizes plugin-specific configuration the agent should know.

## Philosophy

Most config fields have useful defaults. Start minimal and override only when behavior actually needs to change.

## High-impact fields

### `strict_managed_blocks`

This is the most important behavioral switch.

Effects:

- if `inventory` is missing during `create_dp`, strict mode warns and skips inventory update
- if `dp-architecture` is missing during `update_dp`, strict mode warns instead of appending it
- if `dp-additional-info` is missing during `update_dp`, strict mode warns instead of appending it
- `dp-info`, `dp-outputs`, and `dp-dags-docs` are still warned and skipped even when non-strict

### `default_tribe_parent_alias`

Lets `create_tribe` omit `parent_alias`.

### `default_link_strategy`

Used by `create_dp` when `documentation_path` is omitted.

Supported values:

- `explicit_path`
- `parent_remote_url`
- `derived_child_path`

### `asset_policy`

This affects host-side validation of local assets.

Most important field:

- `allowed_asset_roots`

If `create_dp` or `update_dp` uses local files, the host may require those roots.

### `default_dp_assets`

Currently supports:

- `arch_diagram`

Use it when the same architecture image or source pattern is reused often across runs.

## Defaults worth remembering

- `tribe_template_path`: `resources/templates/dataproducts-new-tribe-page.jinja`
- `dp_template_path`: `resources/templates/dataproducts-new-dp-page.jinja`
- `inventory_block_name`: `inventory`
- `dp_info_block_name`: `dp-info`
- `dp_outputs_block_name`: `dp-outputs`
- `dp_dags_block_name`: `dp-dags-docs`
- `dp_architecture_block_name`: `dp-architecture`
- `dp_additional_info_block_name`: `dp-additional-info`

## Agent guidance

If the user says "Ayúdame con la configuración de este plugin", focus on:

1. whether `strict_managed_blocks` should remain strict
2. whether a default tribe parent alias is useful
3. whether local asset roots must be allowed
4. whether a default `arch_diagram` should be configured

When the user only wants host/provider setup, stop and hand that part back to `docops-host` instead of expanding into plugin config automatically.

Do not drift into host provider/profile configuration; that belongs to `docops-host`.
