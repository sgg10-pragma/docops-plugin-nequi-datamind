from typing import Any

from docops_sdk.domain import WarningMessage

from data_products.parser import (
    apply_dag_table_patch,
    apply_output_table_patch,
    extract_managed_block,
    merge_additional_info_patch,
    merge_info_patch,
    parse_additional_info_block,
    parse_dags_table,
    parse_dp_info_block,
    parse_outputs_table,
    render_additional_info_block,
    render_dags_table,
    render_dp_info_block,
    render_outputs_table,
    replace_managed_block,
    replace_or_append_managed_block,
)
from data_products.rendering import render_dp_architecture_block


def update_info_block(
    content: str,
    block_name: str,
    patch,
    *,
    strict: bool,
) -> tuple[str, bool, WarningMessage | None]:
    """Apply an info patch to a managed ``dp-info`` block.

    Args:
        content: Original markdown content of the target page.
        block_name: Managed block name that stores the DP info section.
        patch: Patch payload compatible with ``merge_info_patch``.
        strict: Included for API consistency with other block updaters.

    Returns:
        A tuple ``(content, changed, warning)`` where ``content`` is the updated
        markdown, ``changed`` indicates whether content was modified, and
        ``warning`` is populated when the block is missing.

    Examples:
        >>> update_info_block(content="", block_name="dp-info", patch=None, strict=False)  # doctest: +SKIP
        ('...', False, None)
    """
    block = extract_managed_block(content, block_name)
    if block is None:
        return (
            content,
            False,
            WarningMessage(
                code="missing_dp_info_block",
                message=(
                    "The target page does not contain the managed dp-info block, so the info "
                    "patch was skipped."
                ),
            ),
        )

    current_info = parse_dp_info_block(block.body)
    merged_info = merge_info_patch(current_info, patch)
    if merged_info.model_dump() == current_info.model_dump():
        return content, False, None
    new_content = replace_managed_block(
        content, block, render_dp_info_block(merged_info)
    )
    return new_content, True, None


def update_outputs_block(
    content: str,
    block_name: str,
    patch,
    *,
    strict: bool,
) -> tuple[str, bool, list[WarningMessage]]:
    """Apply an outputs table patch to a managed outputs block.

    Args:
        content: Original markdown content of the target page.
        block_name: Managed block name for outputs data.
        patch: Patch payload compatible with ``apply_output_table_patch``.
        strict: Included for API consistency with other block updaters.

    Returns:
        A tuple ``(content, changed, warnings)`` where ``warnings`` includes
        missing-row diagnostics and, when relevant, missing block warnings.

    Examples:
        >>> update_outputs_block(content="", block_name="dp-outputs", patch=None, strict=False)  # doctest: +SKIP
        ('...', False, [])
    """
    block = extract_managed_block(content, block_name)
    if block is None:
        return (
            content,
            False,
            [
                WarningMessage(
                    code="missing_dp_outputs_block",
                    message=(
                        "The target page does not contain the managed outputs block, so the "
                        "outputs patch was skipped."
                    ),
                )
            ],
        )

    current_rows = parse_outputs_table(block.body)
    merged_rows, missing_updates, missing_deletes = apply_output_table_patch(
        current_rows, patch
    )
    warnings = build_output_patch_warnings(missing_updates, missing_deletes)
    if model_list_dump(merged_rows) == model_list_dump(current_rows):
        return content, False, warnings
    new_content = replace_managed_block(
        content, block, render_outputs_table(merged_rows)
    )
    return new_content, True, warnings


def update_architecture_block(
    content: str,
    block_name: str,
    *,
    strict: bool,
) -> tuple[str, bool, WarningMessage | None]:
    """Ensure the architecture managed block is present and up to date.

    In non-strict mode, the block is appended if missing. In strict mode,
    missing blocks produce a warning and no content changes.

    Args:
        content: Original markdown content of the target page.
        block_name: Managed block name for architecture content.
        strict: Whether missing blocks should be treated as non-updatable.

    Returns:
        A tuple ``(content, changed, warning)`` where ``warning`` is set only
        when strict mode prevents block creation due to a missing block.

    Examples:
        >>> update_architecture_block(content="", block_name="dp-architecture", strict=False)  # doctest: +SKIP
        ('...', True, None)
    """
    rendered_block = render_dp_architecture_block()
    block = extract_managed_block(content, block_name)
    if block is None:
        if strict:
            return (
                content,
                False,
                WarningMessage(
                    code="missing_dp_architecture_block",
                    message=(
                        "The target page does not contain the managed architecture block, so the architecture patch was skipped."
                    ),
                ),
            )
        new_content = replace_or_append_managed_block(
            content,
            block_name,
            rendered_block,
            block_format="markdown",
            append_if_missing=True,
        )
        return new_content, True, None

    if block.body.strip() == rendered_block.strip():
        return content, False, None
    new_content = replace_managed_block(content, block, rendered_block)
    return new_content, True, None


def update_dags_block(
    content: str,
    block_name: str,
    patch,
    *,
    strict: bool,
) -> tuple[str, bool, list[WarningMessage]]:
    """Apply a DAG documentation patch to a managed DAG block.

    Args:
        content: Original markdown content of the target page.
        block_name: Managed block name for DAG documentation rows.
        patch: Patch payload compatible with ``apply_dag_table_patch``.
        strict: Included for API consistency with other block updaters.

    Returns:
        A tuple ``(content, changed, warnings)`` where ``warnings`` includes
        missing-row diagnostics and, when relevant, missing block warnings.

    Examples:
        >>> update_dags_block(content="", block_name="dp-dags-docs", patch=None, strict=False)  # doctest: +SKIP
        ('...', False, [])
    """
    block = extract_managed_block(content, block_name)
    if block is None:
        return (
            content,
            False,
            [
                WarningMessage(
                    code="missing_dp_dags_block",
                    message=(
                        "The target page does not contain the managed DAG documentation block, "
                        "so the DAG patch was skipped."
                    ),
                )
            ],
        )

    current_rows = parse_dags_table(block.body)
    merged_rows, missing_updates, missing_deletes = apply_dag_table_patch(
        current_rows, patch
    )
    warnings = build_dag_patch_warnings(missing_updates, missing_deletes)
    if model_list_dump(merged_rows) == model_list_dump(current_rows):
        return content, False, warnings
    new_content = replace_managed_block(content, block, render_dags_table(merged_rows))
    return new_content, True, warnings


def update_additional_info_block(
    content: str,
    block_name: str,
    patch,
    *,
    strict: bool,
    resolved_markdown: str | None = None,
) -> tuple[str, bool, WarningMessage | None]:
    """Apply an additional-info patch to its managed block.

    In non-strict mode, the block is appended when missing. In strict mode,
    missing blocks produce a warning and no content changes.

    Args:
        content: Original markdown content of the target page.
        block_name: Managed block name for additional information.
        patch: Patch payload compatible with ``merge_additional_info_patch``.
        strict: Whether missing blocks should be treated as non-updatable.
        resolved_markdown: Optional precomputed markdown to write after external
            validation. When omitted, the markdown is derived from the current
            block content plus ``patch``.

    Returns:
        A tuple ``(content, changed, warning)`` with warning populated only for
        strict-mode missing-block scenarios.

    Examples:
        >>> update_additional_info_block(content="", block_name="dp-additional-info", patch=None, strict=False)  # doctest: +SKIP
        ('...', True, None)
    """
    block = extract_managed_block(content, block_name)
    current_markdown = parse_additional_info_block(block.body) if block else None
    merged_markdown = (
        resolved_markdown
        if resolved_markdown is not None
        else merge_additional_info_patch(current_markdown, patch)
    )
    rendered_block = render_additional_info_block(merged_markdown)

    if block is None:
        if strict:
            return (
                content,
                False,
                WarningMessage(
                    code="missing_dp_additional_info_block",
                    message=(
                        "The target page does not contain the managed additional info block, "
                        "so the additional info patch was skipped."
                    ),
                ),
            )
        if not rendered_block:
            return content, False, None
        new_content = replace_or_append_managed_block(
            content,
            block_name,
            rendered_block,
            block_format="markdown",
            append_if_missing=True,
        )
        return new_content, True, None

    if rendered_block == current_markdown:
        return content, False, None
    new_content = replace_managed_block(content, block, rendered_block)
    return new_content, True, None


def build_output_patch_warnings(
    missing_updates, missing_deletes
) -> list[WarningMessage]:
    """Build warning messages for unresolved output table patch operations.

    Args:
        missing_updates: Output patch entries that could not be matched.
        missing_deletes: Output row keys that could not be found for deletion.

    Returns:
        A list of ``WarningMessage`` values describing unresolved update/delete
        operations.

    Examples:
        >>> build_output_patch_warnings([], [])
        []
    """
    warnings: list[WarningMessage] = []
    if missing_updates:
        warnings.append(
            WarningMessage(
                code="output_rows_not_found_for_update",
                message="Some output rows referenced by the patch were not found and were skipped.",
                details={
                    "keys": [
                        {"schema": item.schema_name, "table_name": item.table_name}
                        for item in missing_updates
                    ]
                },
            )
        )
    if missing_deletes:
        warnings.append(
            WarningMessage(
                code="output_rows_not_found_for_delete",
                message="Some output rows requested for deletion were not found.",
                details={
                    "keys": [
                        {"schema": item.schema_name, "table_name": item.table_name}
                        for item in missing_deletes
                    ]
                },
            )
        )
    return warnings


def build_dag_patch_warnings(missing_updates, missing_deletes) -> list[WarningMessage]:
    """Build warning messages for unresolved DAG table patch operations.

    Args:
        missing_updates: DAG patch entries that could not be matched.
        missing_deletes: DAG row keys that could not be found for deletion.

    Returns:
        A list of ``WarningMessage`` values describing unresolved update/delete
        operations.

    Examples:
        >>> build_dag_patch_warnings([], [])
        []
    """
    warnings: list[WarningMessage] = []
    if missing_updates:
        warnings.append(
            WarningMessage(
                code="dag_rows_not_found_for_update",
                message="Some DAG rows referenced by the patch were not found and were skipped.",
                details={"names": [item.name for item in missing_updates]},
            )
        )
    if missing_deletes:
        warnings.append(
            WarningMessage(
                code="dag_rows_not_found_for_delete",
                message="Some DAG rows requested for deletion were not found.",
                details={"names": [item.name for item in missing_deletes]},
            )
        )
    return warnings


def model_list_dump(items) -> list[dict[str, Any]]:
    """Serialize a list of Pydantic-like models into dictionaries.

    Args:
        items: Iterable of objects exposing a ``model_dump`` method.

    Returns:
        A list with one ``dict`` per input model.

    Examples:
        >>> model_list_dump([])
        []
    """
    return [item.model_dump() for item in items]
