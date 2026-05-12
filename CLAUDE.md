# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

A DocOps plugin (`nequi.datamind`) that automates DataMind documentation at Nequi. It registers as a `docops.plugins` entry point and implements three operations over Confluence-like Markdown pages: `create_tribe`, `create_dp`, and `update_dp`.

The package is `docops-plugin-nequi-datamind` (PyPI name), the module is `nequi_datamind` (import name), and the plugin ID is `nequi.datamind` (entry point key).

## Commands

```bash
# Install dependencies (requires SSH access to GitHub for docops-sdk)
poetry install

# Run all tests
poetry run pytest -q

# Run by layer
poetry run pytest tests/parser -q
poetry run pytest tests/plugin -q
poetry run pytest tests/rendering -q

# Run a single file
poetry run pytest tests/plugin/helpers/test_assets.py -q

# Scan a repository for create_dp payload inference
poetry run python skills/docops-plugin-nequi-datamind/scripts/scan_project_context.py --repo /path/to/project

# Inspect current wiki page before building an update_dp patch
poetry run python skills/docops-plugin-nequi-datamind/scripts/inspect_current_page.py --kind dp --input-file current-page.md
```

No lint or type check tooling is configured.

## Architecture

The plugin is layered. Data flows top-to-bottom; parsing flows bottom-to-top.

```
Plugin (plugin/)          ← DocOps SDK integration, command dispatch, ChangeSet building
  └── Rendering (rendering.py) ← Jinja template rendering for new pages
  └── Parser (parser/)    ← Structured Markdown parsing, managed block extraction, patching
  └── Models (models/)    ← Pydantic v2 contracts: commands, config, content, patches, documents
```

**Models** (`models/`) define all typed contracts. `commands.py` uses a discriminated union on `type` to route `create_tribe`, `create_dp`, `update_dp`. `patches.py` holds the partial-update types used by `update_dp`. `base.py` has a strict base model that rejects unknown fields.

**Parser** (`parser/`) reads and writes structured Markdown. `blocks.py` handles managed block extraction and replacement. `sections.py` parses and renders business sections (dp-info, dp-outputs, dp-dags-docs, dp-architecture, dp-additional-info). `patching.py` merges patches into existing parsed documents.

**Rendering** (`rendering.py`) renders Jinja templates from `resources/templates/` to produce new tribe and DP pages.

**Plugin** (`plugin/`) is the DocOps integration layer. `entrypoint.py` implements `NequiDataMindPlugin`. `plans/` contains one module per command (`create_tribe.py`, `create_dp.py`, `update_dp.py`) plus a `registry.py` that maps command type to plan. `helpers/` contains `validation.py`, `links.py` (inventory link resolution), `assets.py` (arch diagram and `additional_info` asset planning), and `managed_blocks.py`.

## Key domain concepts

**Managed blocks** — Sections inside Markdown pages delimited by `<!-- managed:{name}:start -->` ... `<!-- managed:{name}:end -->` sentinels. The plugin reads, rewrites, or appends these blocks. `strict_managed_blocks` controls whether missing blocks are auto-appended or only warned.

**`update_dp` is alias-driven** — It requires `dp_page_alias`, not a raw page path. If you only have a path, coordinate with the host to resolve an alias first.

**`additional_info` assets** — Only image references using `asset://key` syntax trigger uploads. `arch_diagram` is a reserved key and must not appear inside `additional_info.assets`.

**`create_dp` can partially succeed** — If the tribe inventory update fails, the DP page may still be created. The ChangeSet will include warnings.

## Test strategy

Tests mirror the four layers. `tests/conftest.py` provides shared fixtures (example pages, assets, `ExecutionContext`, `DocumentRef`, plugin instance). When changing a layer, run at minimum the corresponding test directory plus any integration tests that exercise it end-to-end.

- Change templates → `pytest tests/rendering tests/parser tests/test_utils_resources.py -q`
- Change `additional_info` or assets → `pytest tests/plugin/helpers/test_assets.py tests/plugin/plans/test_create_dp.py tests/plugin/plans/test_update_dp.py -q`
- Change plugin plans → `pytest tests/plugin -q`

Use realistic Markdown strings in parser tests, not minimal stubs.

## SDK dependency

`docops-sdk` is fetched from a private GitHub repository. Poetry install requires SSH access configured for `github.com/somospragma/docops`. If install fails with a git auth error, fix SSH credentials first.
