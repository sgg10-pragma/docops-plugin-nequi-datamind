# Plugin Overview

This plugin automates DataMind documentation in Nequi through three command-oriented flows.

## What it does

- creates tribe pages with a managed `inventory` block
- creates child Data Product pages
- updates managed sections of an existing Data Product page
- uploads assets explicitly declared for architecture and `additional_info`

## Supported commands

- `create_tribe`
- `create_dp`
- `update_dp`

## Planning model

The plugin does not persist changes directly. It produces a `ChangeSet` for the host.

Typical operations by command:

| Command | Possible operations |
|---|---|
| `create_tribe` | `CreateChildDocumentOperation` |
| `create_dp` | `PutAssetOperation`, `CreateChildDocumentOperation`, `UpdateDocumentOperation` |
| `update_dp` | `PutAssetOperation`, `UpdateDocumentOperation` |

## Domain responsibilities

This skill should help the agent:

- choose the correct plugin command
- build a valid payload
- understand plugin-specific config and defaults
- understand managed blocks and assets
- react correctly to plugin warnings and notes

This skill should not replace `wikiops-host` for execution, page reads, or provider setup.

## Typical use cases

- create a tribe page for a new team
- create a new Data Product page from a repository or a known design
- update the managed sections of an existing Data Product page after repo changes
- prepare assets for architecture and additional info
