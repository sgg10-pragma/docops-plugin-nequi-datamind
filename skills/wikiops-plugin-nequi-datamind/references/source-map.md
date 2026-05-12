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

- `src/nequi_datamind/resources/examples/create_tribe_input.yaml`
- `src/nequi_datamind/resources/examples/create_dp_input.yaml`
- `src/nequi_datamind/resources/examples/update_dp_input.yaml`

## Behavioral code sources

- `src/nequi_datamind/plugin/entrypoint.py`
- `src/nequi_datamind/plugin/plans/registry.py`
- `src/nequi_datamind/plugin/helpers/assets.py`
- `src/nequi_datamind/models/config.py`
- `src/nequi_datamind/models/commands.py`
- `src/nequi_datamind/models/content.py`
- `src/nequi_datamind/parser/documents.py`

## Behavioral tests

- `tests/plugin/plans/test_create_tribe.py`
- `tests/plugin/plans/test_create_dp.py`
- `tests/plugin/plans/test_update_dp.py`
- `tests/plugin/helpers/test_assets.py`
- `tests/plugin/helpers/test_links.py`
- `tests/plugin/helpers/test_managed_blocks.py`
- `tests/models/test_commands_and_config.py`

## Host coordination references

- `/home/sgg10/home/github/wikiops/wikiops/skills/wikiops-host/SKILL.md`
- `/home/sgg10/home/github/wikiops/wikiops/skills/wikiops-host/references/workflows.md`
- `/home/sgg10/home/github/wikiops/wikiops/docs/execution-flow.md`
