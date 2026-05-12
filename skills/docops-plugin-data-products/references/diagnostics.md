# Diagnostics Guide

This file groups the warnings and notes the agent is most likely to see.

## How to interpret them

- `notes` explain valid planning decisions or effective changes
- `warnings` mean partial results, omissions, or input contract issues

## High-value warnings

### `missing_tribe_parent_alias`

Meaning:

- `create_tribe` has no parent alias and config has no default

Action:

- ask for `parent_alias` or configure `default_tribe_parent_alias`

### `missing_dp_architecture_asset`

Meaning:

- `create_dp` did not receive `arch_diagram` and config has no default

Action:

- ask for the architecture image path or configure `default_dp_assets.arch_diagram`

### `missing_inventory_block`

Meaning:

- the tribe page exists but its managed inventory block could not be updated

Action:

- explain that the child page may still be created, but the inventory update was skipped

### `inventory_parse_failed`

Meaning:

- the inventory block exists but the table cannot be parsed

Action:

- tell the user the tribe page inventory likely needs manual normalization before retrying

### `missing_dp_info_block`, `missing_dp_outputs_block`, `missing_dp_dags_block`

Meaning:

- the page exists, but the expected managed block is missing during `update_dp`

Action:

- explain that this section was skipped; the page likely drifted away from the expected template

### `missing_dp_architecture_block`, `missing_dp_additional_info_block`

Meaning:

- a managed block is missing and strict mode prevented silent creation

Action:

- either restore the block or switch to non-strict behavior intentionally

### `additional_info_assets_not_referenced`

Meaning:

- assets were declared in `additional_info.assets` but not actually used by images

Action:

- remove the unused declarations or add image references

### `additional_info_asset_refs_missing`

Meaning:

- markdown references an asset key that was not declared and is not already available

Action:

- declare the missing key or remove the reference

## High-value notes

### `documentation_link_derived_from_remote_url`

Meaning:

- the inventory link for a new DP was derived from the tribe page `remote_url`

### `documentation_link_derived_from_path`

Meaning:

- the inventory link was derived from the child path

### `documentation_link_fell_back_to_path`

Meaning:

- the preferred remote-url path derivation could not be used, so the plugin fell back to the child path

### `dp_info_updated`, `dp_outputs_updated`, `dp_dags_updated`, `dp_architecture_updated`, `dp_additional_info_updated`

Meaning:

- a specific managed section changed during `update_dp`

### `no_changes`

Meaning:

- the proposed patch produced no effective markdown or asset changes

Action:

- tell the user nothing changed and explain whether the input was redundant or too narrow
