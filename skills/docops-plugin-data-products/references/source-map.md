# Source Map

This file lists the repo artifacts that are the source of truth for this skill.

## Primary human-facing docs

- `README.md`
- `docs/quickstart.md`
- `docs/concepts/input-adaptation.md`
- `docs/concepts/command-lifecycle.md`
- `docs/concepts/managed-blocks.md`
- `docs/reference/configuration.md`
- `docs/reference/commands/create-tribe.md`
- `docs/reference/commands/create-dp.md`
- `docs/reference/commands/update-dp.md`
- `docs/reference/additional-info-assets.md`
- `docs/reference/diagnostics.md`

## Canonical examples

- `src/data_products/resources/examples/create_tribe_input.yaml`
- `src/data_products/resources/examples/create_dp_input.yaml`
- `src/data_products/resources/examples/update_dp_input.yaml`

## Behavioral code sources

- `src/data_products/plugin/entrypoint.py`
- `src/data_products/plugin/plans/registry.py`
- `src/data_products/plugin/helpers/assets.py`
- `src/data_products/models/config.py`
- `src/data_products/models/commands.py`
- `src/data_products/models/content.py`
- `src/data_products/parser/documents.py`

## Behavioral tests

- `tests/plugin/plans/test_create_tribe.py`
- `tests/plugin/plans/test_create_dp.py`
- `tests/plugin/plans/test_update_dp.py`
- `tests/plugin/helpers/test_assets.py`
- `tests/plugin/helpers/test_links.py`
- `tests/plugin/helpers/test_managed_blocks.py`
- `tests/models/test_commands_and_config.py`

## Host coordination references

These files live in the `docops` host repository (`github.com/somospragma/docops`):

- `skills/docops-host/SKILL.md`
- `skills/docops-host/references/workflows.md`
- `docs/execution-flow.md`
