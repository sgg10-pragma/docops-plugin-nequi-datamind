# Command Reference

This file helps the agent choose the right `command.type` and ask the right follow-up questions.

## Root shape

All payloads start like this:

```yaml
command:
  type: ...
```

The plugin is strict:

- `command` is required
- `command.type` is required
- extra fields are rejected

## `create_tribe`

Use this when the user wants a new tribe page.

Required:

- `tribe_name`

Conditionally required:

- `parent_alias` if plugin config does not already provide `default_tribe_parent_alias`

Optional but useful:

- `cell_name`
- `purpose`
- `inventory`

When to ask questions:

- if the parent alias is unknown
- if the user wants seed rows in the tribe inventory

Typical result:

- one `CreateChildDocumentOperation`

## `create_dp`

Use this when the user wants to create a new Data Product page under a tribe.

Required root fields:

- `tribe_page_alias`
- `status`
- `platform`
- `page`

Optional root fields:

- `child_title`
- `inventory_name`
- `documentation_path`
- `documentation_link_label`
- `link_strategy`

### `page`

Important fields:

- `name`
- `service_id`
- `github_link`
- `info`
- `outputs`
- `dags`
- `assets.arch_diagram`
- `additional_info`

### Ask these questions if missing

- Which tribe alias should contain the new page?
- What status should appear in the inventory?
- What platform should appear in the inventory?
- What is the Service ID?
- What is the GitHub URL?
- What are frequency, execution date, and execution time?
- Where is the architecture diagram file?

### Important behavior

- `arch_diagram` is required unless config defines a default asset
- `additional_info.assets` are uploaded only if referenced by images in the markdown
- if DAG links are still unknown, ask for them or defer DAG creation/update rather than inventing placeholders
- the command may still create the child page even if inventory update is skipped with a warning

## `update_dp`

Use this when the page already exists and only managed sections should change.

Required:

- `dp_page_alias`
- `patch`

Do not use a raw path field in the plugin payload. The plugin expects an alias, not a page path.

If you only know the path of the page to update:

1. return to `wikiops-host`
2. read the page with `docs get --path` or create/use a ref alias in config
3. come back with a usable `dp_page_alias`

Patch sections:

- `info`
- `outputs`
- `dags`
- `assets`
- `additional_info`

Exact patch keys for tables:

- `replace_all`
- `append`
- `update`
- `delete`

Do not use `replace`.

### Best practice

Before constructing `update_dp`, inspect the current page content first through `wikiops-host`, then parse it with `scripts/inspect_current_page.py`.

### Ask these questions if missing

- Which existing page alias should be updated?
- Which sections actually changed?
- Did the architecture diagram change?
- Does `additional_info` need new image assets?

### Important behavior

- `patch.info` is a merge, not a full replacement
- `patch.outputs` and `patch.dags` are table patches with `replace_all`, `delete`, `update`, `append`
- `patch.assets.arch_diagram` refreshes the architecture asset
- `update_dp` may emit only asset operations if markdown itself does not change
- `patch.info.sources` is a list of strings
- if the current page matters, reading and parsing it first is the default path, not an optional extra

### Important behavior for links and unknown values

- if DAG documentation or lifespan links are unknown, ask or defer that part of the patch
- do not invent `N/A` values unless the user explicitly wants placeholders documented in the wiki
- if the payload has already failed validation multiple times, rebuild from the canonical example instead of patching the broken draft repeatedly

## Command selection shortcut

Use this heuristic:

- new tribe landing page -> `create_tribe`
- new Data Product page under an existing tribe -> `create_dp`
- changes to a page that already exists -> `update_dp`
