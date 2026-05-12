---
name: wikiops-plugin-nequi-datamind
description: Use this skill when the user wants to work with the `nequi.datamind` WikiOps plugin in natural language: configure the plugin, choose between `create_tribe`, `create_dp`, or `update_dp`, derive a valid plugin input YAML from repository context, prepare `additional_info` and assets, interpret warnings and notes, or inspect current page structure before building a more accurate update payload. If `wikiops-host` is available, use this skill to build the plugin-specific payload and hand execution back to `wikiops-host` for `docs get`, `wikiops run`, plan/apply, and verification.
compatibility: Requires Python 3.10+, Poetry, and the plugin repository dependencies installed. The helper scripts assume this skill lives inside the `wikiops-plugin-nequi-datamind` repository.
metadata:
  author: sgg10
  scope: plugin-domain
  plugin_id: nequi.datamind
  version: "0.1.0"
---

# WikiOps Plugin Nequi DataMind

## Use this skill when

Use this skill when the user wants help with the domain logic of the `nequi.datamind` plugin:

- choose the correct plugin command
- configure plugin-specific settings
- build or repair a valid plugin `input.yaml`
- translate natural language into `create_tribe`, `create_dp`, or `update_dp`
- scan a project repository to propose a Data Product payload
- understand managed blocks, `additional_info`, and plugin assets
- explain plugin warnings or notes
- inspect the current page structure before producing an `update_dp` payload

## Do not use this skill for

Do not use this skill as the primary source of truth for host runtime execution.

Use `wikiops-host` for:

- configuring the `wikiops` host itself
- configuring providers and profiles
- reading current page content with `wikiops docs get`
- executing `wikiops run`
- reviewing `=== CHANGESET ===`, `=== DIFF ===`, and `=== APPLY RESULT ===`
- post-run verification

## Companion host skill

This skill is designed to work together with `wikiops-host`.

Use this plugin skill for:

- plugin-specific input YAML design
- command selection inside the plugin domain
- domain rules and validation
- managed block behavior
- plugin-specific templates, examples, and defaults
- deciding which assets or refs the plugin needs

Return to `wikiops-host` for:

- `docs get`
- `wikiops run`
- host config and provider setup
- plan/apply verification

Recommended handoff:

1. Use `wikiops-host` to inspect current config, refs, and page state
2. Use this skill to build or update the correct plugin payload
3. Return to `wikiops-host` to run `wikiops run` in plan mode
4. Inspect the plan and diff
5. If persistence is desired, use `wikiops-host` to run `wikiops run --apply`
6. Use `wikiops-host` again to verify the final page content

## Supported commands

The plugin supports exactly these `command.type` values:

- `create_tribe`
- `create_dp`
- `update_dp`

Inputs are strict. Unknown fields are rejected.

For exact command details, read:

- [Command reference](references/commands.md)

## Default workflow

1. Identify whether the user needs:
   - a new tribe page
   - a new Data Product page
   - a patch over an existing Data Product page

2. If the request is ambiguous, ask a short targeted question before building YAML.

3. If the user wants to create or update a Data Product from an existing codebase:
   - inspect the target repository with `scripts/scan_project_context.py`
   - collect missing business fields from the user in one batch

4. If the user wants to update an existing page:
   - ask `wikiops-host` to fetch the current page markdown first
   - inspect that markdown with `scripts/inspect_current_page.py`
   - build the smallest valid `update_dp` payload that matches the intended change
   - do not skip the page-read step unless the user explicitly insists on a blind patch

5. Produce a ready-to-run plugin payload.

6. Hand execution back to `wikiops-host`.

## Ask concise questions when information is missing

When required data is missing, ask only for what the plugin truly needs.

### For `create_tribe`

Usually ask for:

- `tribe_name`
- parent alias if no default exists
- optional inventory seed rows if the user wants them now

### For `create_dp`

Usually ask for:

- `tribe_page_alias`
- `status`
- `platform`
- `page.name`
- `service_id`
- `github_link`
- `page.info.description`
- `page.info.frequency`
- `page.info.execution_date`
- `page.info.execution_time`
- `page.assets.arch_diagram` unless config already provides a default

### For `update_dp`

Usually ask for:

- `dp_page_alias`
- which sections changed: `info`, `outputs`, `dags`, `assets.arch_diagram`, `additional_info`
- any new local assets required by those changes

For `update_dp`, prefer reading the current page first instead of guessing the existing shape from repository context alone.

Ask in one grouped message whenever possible instead of one field at a time.

## Available scripts

### `scripts/scan_project_context.py`

Use this to inspect a project repository and produce a structured JSON summary for `create_dp` or `update_dp` preparation.

Example:

```bash
poetry run python scripts/scan_project_context.py --repo /path/to/project
```

Use it when the user says things like:

- "Escanea el proyecto actual y crea el DP correspondiente en WikiOps"
- "Ayúdame a armar el input de create_dp desde este repo"

### `scripts/inspect_current_page.py`

Use this after `wikiops-host` retrieves the current markdown from WikiOps. It parses the current page with the plugin's real parser and returns a structured summary.

Example:

```bash
poetry run python scripts/inspect_current_page.py --kind dp --input-file current-page.md
```

Use it when the user says things like:

- "Ayúdame a actualizar este DP"
- "Lee la página actual y genera un patch más exacto"

## Behavioral rules

- Do not invent `command.type`; it must be exactly one of the supported values
- Do not add undeclared YAML fields
- Use `schema` in YAML for outputs, not `schema_name`
- For `create_dp`, `arch_diagram` is required unless plugin config already provides a default
- For `update_dp`, use `dp_page_alias`, not a raw page path field
- If you only know the page path, hand off to `wikiops-host` to read the page or to add/use a ref alias first
- Do not declare `arch_diagram` inside `additional_info.assets`; it is a reserved key
- In `additional_info`, only image references count for `asset://key`
- Normal markdown links like `[file](asset://key)` do not trigger asset uploads
- Code blocks and inline code do not count as asset references
- `patch.outputs` and `patch.dags` only accept `replace_all`, `append`, `update`, and `delete`
- Do not use `replace`; use `replace_all` when a full table replacement is intended
- `patch.info.sources` is `list[str]`, not a list of structured objects
- If real DAG documentation links are still unknown, ask for them or defer that part of the update; do not invent placeholders like `N/A` unless the user explicitly wants placeholders
- Prefer the smallest valid patch for `update_dp` instead of rewriting every section
- If the current page matters, inspect it before building the patch
- If a YAML draft has already been edited several times and validation keeps failing, rebuild it cleanly from the canonical example instead of patching a broken draft again

## High-value gotchas

- `create_dp` can partially succeed even if the tribe inventory update is skipped
- `strict_managed_blocks` changes whether some missing blocks are appended or only warned
- `dp-info`, `dp-outputs`, and `dp-dags-docs` are not auto-created during `update_dp`
- Warnings about `additional_info` assets usually mean the input contract is wrong, not that the warning is safe to ignore
- If `documentation_path` is omitted, link derivation depends on `link_strategy` or plugin defaults
- `update_dp` is alias-driven; if you only have a path, coordinate with `wikiops-host` first

## Natural-language intents this skill should handle

- "Escanea el proyecto actual y crea el DP correspondiente en WikiOps"
- "Ayúdame con la configuración de este plugin"
- "Quiero crear la página de una tribu nueva"
- "Quiero crear el Data Product de este repo"
- "Quiero actualizar la documentación del DP con estos cambios"
- "Explícame este warning `missing_dp_architecture_asset`"
- "Genera un input temporal para correr `nequi.datamind`"
- "Dame un `update_dp` preciso usando el contenido actual de la página"

## Validation loop

1. Choose the command first
2. Confirm required aliases and fields
3. If the request depends on project context, run `scan_project_context.py`
4. If the request depends on current page state, ask `wikiops-host` to read the page and run `inspect_current_page.py`
5. Build the payload
6. Re-check assets, reserved keys, and `additional_info` references
7. Hand off to `wikiops-host`

## Bundled files

- [Plugin overview](references/plugin-overview.md)
- [Command reference](references/commands.md)
- [Configuration reference](references/configuration.md)
- [Assets and additional_info](references/assets-and-additional-info.md)
- [Diagnostics guide](references/diagnostics.md)
- [Host handoff](references/host-handoff.md)
- [Project scanning guide](references/project-scanning.md)
- [Source map](references/source-map.md)
- [Example inputs](assets/examples/)
- [Command checklists](assets/checklists/)
- [Activation eval queries](assets/eval-queries.json)

## Design note

This skill includes two small scripts because they encapsulate fragile, repetitive logic that would otherwise be re-invented every run:

- repository scanning for payload inference
- parsing current wiki markdown with the plugin's own parser before building an update payload
