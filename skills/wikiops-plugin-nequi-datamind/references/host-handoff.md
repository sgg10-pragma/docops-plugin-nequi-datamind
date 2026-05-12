# Host Handoff

This file defines how this plugin skill should collaborate with `wikiops-host`.

## Use this skill for

- selecting `create_tribe`, `create_dp`, or `update_dp`
- building plugin-specific YAML
- understanding config defaults and strict mode
- understanding managed blocks
- deciding assets and `additional_info`
- interpreting plugin warnings and notes

## Use `wikiops-host` for

- configuring the host and providers
- inspecting installed plugins/providers
- reading current page content with `wikiops docs get`
- executing `wikiops run`
- reviewing `ChangeSet`, diff, and apply results
- verifying final page content after apply

## Recommended collaboration pattern

### Create flow

1. `wikiops-host` confirms runtime and plugin availability
2. this skill builds a valid `create_tribe` or `create_dp` payload
3. `wikiops-host` runs plan mode
4. `wikiops-host` optionally applies changes

### Update flow

1. `wikiops-host` reads the current page markdown
2. this skill parses that markdown with `scripts/inspect_current_page.py`
3. this skill builds the smallest valid `update_dp` payload
4. `wikiops-host` runs the plan and optionally apply
5. `wikiops-host` re-reads the page to verify the final state

This is the default update path. Do not skip step 1 unless the user explicitly accepts a blind patch.

## Important rule

If page state matters, do not build `update_dp` blindly from memory or only from the repo. Always prefer reading the current page first.

## Sample workspace

The sample workspace used during development is:

```text
/home/sgg10/companies/pragma/clients-accounts/nequi/samples/azure-devops-wiki-api
```

That sample is useful for validating the host + plugin handoff end to end.
