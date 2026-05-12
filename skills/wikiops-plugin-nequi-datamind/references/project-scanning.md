# Project Scanning Guide

This file explains how the skill should use project scanning to help produce a `create_dp` or `update_dp` payload.

## Goal

Turn repository context into structured hints, not false certainty.

The scanner should help infer:

- repository name
- likely GitHub URL
- likely description
- likely pipeline/components
- likely DAG names
- likely DAG documentation and lifespan links when they are embedded in DAG files
- likely outputs from Glue metadata files
- candidate source strings from validation and transform settings
- likely local image candidates
- missing questions that still require user confirmation

## Default script

Use:

```bash
poetry run python scripts/scan_project_context.py --repo /path/to/target-project
```

## Good sources to inspect

- `README*`
- `docs/`
- `pyproject.toml`
- `package.json`
- `requirements*.txt`
- `Dockerfile`
- `Makefile`
- image files such as `*.png`, `*.jpg`, `*.svg`
- directories or files containing `dag`

## Good inferences

Safe to infer:

- candidate repository URL from `.git/config`
- candidate repo name from directory name
- candidate architecture image paths from file names
- candidate DAG names from file names and references
- candidate DAG documentation and lifespan links from DAG descriptions
- candidate outputs from `metadata/*_metadata.yml`
- candidate source strings from DAG validation and transform variables
- candidate components from strong signals like `airflow`, `dbt`, `glue`, `spark`

Do not infer with false confidence:

- final `status`
- final `platform`
- exact `service_id`
- exact `execution_date`
- exact `execution_time`
- final tribe alias

Even when the scanner finds strong candidates, unknown business values should stay in `questions_to_confirm` instead of being silently invented.

Ask those when needed.

## Typical scanning workflow

1. Run the scanner on the target project
2. Read the JSON output
3. Fill whatever can be inferred safely
4. Ask only for the remaining required business fields
5. Build the final plugin payload

## Important limitation

The scanner is a helper. It does not replace reading the current WikiOps page when preparing `update_dp`.
