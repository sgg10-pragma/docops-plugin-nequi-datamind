from typing import List

from nequi_datamind.models import (
    DataProductAdditionalInfoPatch,
    DataProductInfo,
    DataProductInfoPatch,
    DataProductOutput,
    DataProductOutputTablePatch,
    DataProductOutputPatch,
    DataProductOutputRowKey,
    DataProductDagRow,
    DataProductDagRowKey,
    DataProductDagRowPatch,
    DataProductDagTablePatch,
)


_INFO_CLEAR_VALUES = {
    "description": "",
    "frequency": "",
    "execution_date": "",
    "execution_time": "",
    "sources": [],
    "components": [],
    "developer": "",
}
_OUTPUT_CLEAR_VALUES = {
    "domain": "",
    "subdomain": "",
    "description": "",
    "partitioning": "",
}
_DAG_CLEAR_VALUES = {
    "documentation_link": "",
    "lifespan_link": "",
}
_ADDITIONAL_INFO_CLEAR_VALUES = {
    "markdown_content": "",
}


def _coerce_patch_value(
    field_name: str, value: object, empty_values: dict[str, object]
) -> object:
    """Coerce ``None`` patch values to a configured clear/default value.

    Args:
        field_name: Field being updated.
        value: Incoming patch value for the field.
        empty_values: Mapping of field names to their clear/default values.

    Returns:
        The original ``value`` when it is not ``None``; otherwise the configured
        clear value from ``empty_values`` for ``field_name``.

    Examples:
        >>> _coerce_patch_value("description", None, {"description": ""})
        ''
        >>> _coerce_patch_value("description", "updated", {"description": ""})
        'updated'
    """
    if value is None:
        return empty_values[field_name]
    return value


def _output_key(
    item: DataProductOutput | DataProductOutputPatch | DataProductOutputRowKey,
) -> tuple[str, str]:
    """Build a normalized key for output rows.

    Args:
        item: Output-like model containing ``schema_name`` and ``table_name``.

    Returns:
        A tuple ``(schema_name, table_name)`` normalized with trimming and
        lowercase conversion.

    Examples:
        >>> class Row:
        ...     schema_name = "  Core "
        ...     table_name = " Payments "
        >>> _output_key(Row())
        ('core', 'payments')
    """
    return (item.schema_name.strip().lower(), item.table_name.strip().lower())


def _dag_key(
    item: DataProductDagRow | DataProductDagRowPatch | DataProductDagRowKey,
) -> str:
    """Build a normalized key for DAG rows.

    Args:
        item: DAG-like model containing ``name``.

    Returns:
        The row name normalized with trimming and lowercase conversion.

    Examples:
        >>> class Dag:
        ...     name = " Daily_Job "
        >>> _dag_key(Dag())
        'daily_job'
    """
    return item.name.strip().lower()


def _find_output_index(
    rows: list[DataProductOutput],
    item: DataProductOutput | DataProductOutputPatch | DataProductOutputRowKey,
) -> int | None:
    """Find the index of an output row by normalized output key.

    Args:
        rows: Existing output rows.
        item: Output-like model used as lookup key.

    Returns:
        The zero-based row index when found; otherwise ``None``.

    Examples:
        >>> # Returns the position of the row matching schema/table key.
        >>> _find_output_index([], None) is None  # doctest: +SKIP
        True
    """
    key = _output_key(item)
    for index, row in enumerate(rows):
        if _output_key(row) == key:
            return index
    return None


def _find_dag_index(
    rows: list[DataProductDagRow],
    item: DataProductDagRow | DataProductDagRowPatch | DataProductDagRowKey,
) -> int | None:
    """Find the index of a DAG row by normalized DAG key.

    Args:
        rows: Existing DAG rows.
        item: DAG-like model used as lookup key.

    Returns:
        The zero-based row index when found; otherwise ``None``.

    Examples:
        >>> # Returns the position of the row matching the DAG name.
        >>> _find_dag_index([], None) is None  # doctest: +SKIP
        True
    """
    key = _dag_key(item)
    for index, row in enumerate(rows):
        if _dag_key(row) == key:
            return index
    return None


def merge_info_patch(
    current: DataProductInfo, patch: DataProductInfoPatch
) -> DataProductInfo:
    """Merge a data product info patch into current info values.

    Fields explicitly set in ``patch`` are applied. ``None`` values are coerced
    to clear/default values according to ``_INFO_CLEAR_VALUES``.

    Args:
        current: Current data product info.
        patch: Partial update payload.

    Returns:
        A validated ``DataProductInfo`` instance with merged values.

    Examples:
        >>> # Applies only fields present in patch.model_fields_set.
        >>> merge_info_patch(current=None, patch=None)  # doctest: +SKIP
        DataProductInfo(...)
    """
    values = current.model_dump()
    for field_name in patch.model_fields_set:
        values[field_name] = _coerce_patch_value(
            field_name,
            getattr(patch, field_name),
            _INFO_CLEAR_VALUES,
        )
    return DataProductInfo.model_validate(values)


def merge_additional_info_patch(
    current: str | None, patch: DataProductAdditionalInfoPatch
) -> str:
    """Merge an additional-info patch into the current markdown content.

    Args:
        current: Current additional-info markdown content, if any.
        patch: Partial update payload for additional-info.

    Returns:
        The merged markdown content. Explicit ``None`` clears the content to an
        empty string. When the patch does not set ``markdown_content``, the
        current value is preserved.
    """
    values = {"markdown_content": current or ""}
    if "markdown_content" in patch.model_fields_set:
        values["markdown_content"] = _coerce_patch_value(
            "markdown_content",
            patch.markdown_content,
            _ADDITIONAL_INFO_CLEAR_VALUES,
        )
    return values["markdown_content"]


def apply_output_table_patch(
    rows: List[DataProductOutput],
    patch: DataProductOutputTablePatch,
) -> tuple[
    List[DataProductOutput], List[DataProductOutputPatch], List[DataProductOutputRowKey]
]:
    """Apply output table patch operations over existing rows.

    Operation order is: ``replace_all`` (optional), ``delete``, ``update``, then
    ``append`` (upsert-by-key behavior).

    Args:
        rows: Current output rows.
        patch: Table patch containing replace/delete/update/append instructions.

    Returns:
        A tuple ``(updated_rows, missing_updates, missing_deletes)`` where:
        ``updated_rows`` is the final row state,
        ``missing_updates`` lists update entries that could not be matched,
        ``missing_deletes`` lists delete keys that did not match any row.

    Examples:
        >>> # Applies patch operations and reports unresolved updates/deletes.
        >>> apply_output_table_patch(rows=[], patch=None)  # doctest: +SKIP
        ([], [], [])
    """
    updated_rows = (
        list(patch.replace_all) if patch.replace_all is not None else list(rows)
    )

    missing_deletes: List[DataProductOutputRowKey] = []
    for delete_key in patch.delete:
        before = len(updated_rows)
        updated_rows = [
            row for row in updated_rows if _output_key(row) != _output_key(delete_key)
        ]
        if before == len(updated_rows):
            missing_deletes.append(delete_key)

    missing_updates: List[DataProductOutputPatch] = []
    for row_patch in patch.update:
        index = _find_output_index(updated_rows, row_patch)
        if index is None:
            missing_updates.append(row_patch)
            continue
        merged = updated_rows[index].model_dump()
        for field_name in row_patch.model_fields_set:
            if field_name in {"schema_name", "table_name"}:
                continue
            merged[field_name] = _coerce_patch_value(
                field_name,
                getattr(row_patch, field_name),
                _OUTPUT_CLEAR_VALUES,
            )
        updated_rows[index] = DataProductOutput.model_validate(merged)

    for append_row in patch.append:
        index = _find_output_index(updated_rows, append_row)
        if index is None:
            updated_rows.append(append_row)
            continue
        updated_rows[index] = append_row

    return updated_rows, missing_updates, missing_deletes


def apply_dag_table_patch(
    rows: List[DataProductDagRow],
    patch: DataProductDagTablePatch,
) -> tuple[
    List[DataProductDagRow], List[DataProductDagRowPatch], List[DataProductDagRowKey]
]:
    """Apply DAG table patch operations over existing rows.

    Operation order is: ``replace_all`` (optional), ``delete``, ``update``, then
    ``append`` (upsert-by-name behavior).

    Args:
        rows: Current DAG rows.
        patch: Table patch containing replace/delete/update/append instructions.

    Returns:
        A tuple ``(updated_rows, missing_updates, missing_deletes)`` where:
        ``updated_rows`` is the final row state,
        ``missing_updates`` lists update entries that could not be matched,
        ``missing_deletes`` lists delete keys that did not match any row.

    Examples:
        >>> # Applies patch operations and reports unresolved updates/deletes.
        >>> apply_dag_table_patch(rows=[], patch=None)  # doctest: +SKIP
        ([], [], [])
    """
    updated_rows = (
        list(patch.replace_all) if patch.replace_all is not None else list(rows)
    )

    missing_deletes: List[DataProductDagRowKey] = []
    for delete_key in patch.delete:
        before = len(updated_rows)
        updated_rows = [
            row for row in updated_rows if _dag_key(row) != _dag_key(delete_key)
        ]
        if before == len(updated_rows):
            missing_deletes.append(delete_key)

    missing_updates: List[DataProductDagRowPatch] = []
    for row_patch in patch.update:
        index = _find_dag_index(updated_rows, row_patch)
        if index is None:
            missing_updates.append(row_patch)
            continue
        merged = updated_rows[index].model_dump()
        for field_name in row_patch.model_fields_set:
            if field_name == "name":
                continue
            merged[field_name] = _coerce_patch_value(
                field_name,
                getattr(row_patch, field_name),
                _DAG_CLEAR_VALUES,
            )
        updated_rows[index] = DataProductDagRow.model_validate(merged)

    for append_row in patch.append:
        index = _find_dag_index(updated_rows, append_row)
        if index is None:
            updated_rows.append(append_row)
            continue
        updated_rows[index] = append_row

    return updated_rows, missing_updates, missing_deletes
