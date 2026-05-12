from docops_sdk.contracts import PluginManifest, PluginResourceProvider
from docops_sdk.domain import (
    ChangeSet,
    ExecutionContext,
    NoteMessage,
    PutAssetOperation,
    UpdateDocumentOperation,
    WarningMessage,
)

from data_products.models import (
    DP_ARCHITECTURE_ASSET_KEY,
    DataProductsConfig,
    UpdateDpCommand,
)
from data_products.parser import (
    extract_managed_block,
    merge_additional_info_patch,
    parse_additional_info_block,
)

from ..helpers.assets import (
    extract_asset_image_keys,
    plan_additional_info_asset_operations,
    plan_asset_operation,
    resolve_update_dp_architecture_asset,
)
from ..helpers.managed_blocks import (
    update_additional_info_block,
    update_architecture_block,
    update_dags_block,
    update_info_block,
    update_outputs_block,
)


def required_ref_aliases(
    config: DataProductsConfig,
    command: UpdateDpCommand,
) -> set[str]:
    """Return the document aliases required by the update-DP plan.

    Args:
        config: Plugin configuration object. Included for signature consistency
            across plans, but not used to resolve aliases in this flow.
        command: Update command containing the target DP page alias.

    Returns:
        A set with the single required alias: ``command.dp_page_alias``.

    Examples:
        >>> required_ref_aliases(config=None, command=None)  # doctest: +SKIP
        {'dp_page_alias'}
    """
    del config
    return {command.dp_page_alias}


def build_changeset(
    ctx: ExecutionContext,
    config: DataProductsConfig,
    command: UpdateDpCommand,
    *,
    resources: PluginResourceProvider,
    manifest: PluginManifest,
) -> ChangeSet:
    """Build the update-DP ``ChangeSet`` for managed sections.

    The planner applies each optional patch section (info, additional info,
    outputs, DAGs, architecture) in sequence, collecting notes and warnings,
    and emits a final page update only when effective content changes occur.

    Args:
        ctx: Execution context containing resolved documents by alias.
        config: Plugin configuration with managed block names and strict mode.
        command: Update-DP command payload with optional patch sections.
        resources: Resource provider parameter kept for interface consistency;
            not used by this planner.
        manifest: Plugin manifest used to populate ``ChangeSet.plugin_id``.

    Returns:
        A ``ChangeSet`` containing:
        - optional ``PutAssetOperation`` entries for architecture replacements,
        - an ``UpdateDocumentOperation`` when content changed,
        - collected warnings and notes.
        If no effective content change is produced, returns a notes/warnings-only
        changeset without document operations.

    Examples:
        >>> build_changeset(ctx=None, config=None, command=None, resources=None, manifest=None)  # doctest: +SKIP
        ChangeSet(...)
    """
    del resources

    dp_doc = ctx.documents[command.dp_page_alias]
    updated_content = dp_doc.content
    asset_operations: list[PutAssetOperation] = []
    warnings: list[WarningMessage] = []
    notes: list[NoteMessage] = []
    available_asset_keys = extract_asset_image_keys(dp_doc.content)

    if command.patch.info is not None:
        updated_content, info_changed, info_warning = update_info_block(
            updated_content,
            config.dp_info_block_name,
            command.patch.info,
            strict=config.strict_managed_blocks,
        )
        if info_warning:
            warnings.append(info_warning)
        if info_changed:
            notes.append(
                NoteMessage(
                    code="dp_info_updated",
                    message="The managed dp-info block will be updated.",
                )
            )

    if command.patch.outputs is not None:
        updated_content, outputs_changed, output_warnings = update_outputs_block(
            updated_content,
            config.dp_outputs_block_name,
            command.patch.outputs,
            strict=config.strict_managed_blocks,
        )
        warnings.extend(output_warnings)
        if outputs_changed:
            notes.append(
                NoteMessage(
                    code="dp_outputs_updated",
                    message="The managed outputs table will be updated.",
                )
            )

    if command.patch.dags is not None:
        updated_content, dags_changed, dag_warnings = update_dags_block(
            updated_content,
            config.dp_dags_block_name,
            command.patch.dags,
            strict=config.strict_managed_blocks,
        )
        warnings.extend(dag_warnings)
        if dags_changed:
            notes.append(
                NoteMessage(
                    code="dp_dags_updated",
                    message="The managed DAG documentation table will be updated.",
                )
            )

    architecture_asset = resolve_update_dp_architecture_asset(command)
    if architecture_asset is not None:
        updated_content, architecture_changed, architecture_warning = (
            update_architecture_block(
                updated_content,
                config.dp_architecture_block_name,
                strict=config.strict_managed_blocks,
            )
        )
        if architecture_warning:
            warnings.append(architecture_warning)
        else:
            asset_operations.append(
                plan_asset_operation(
                    asset_key=DP_ARCHITECTURE_ASSET_KEY,
                    asset_definition=architecture_asset,
                    parent_document_ref=dp_doc.ref,
                    reason="Upload the replacement architecture diagram for the Data Product page.",
                )
            )
            available_asset_keys.add(DP_ARCHITECTURE_ASSET_KEY)
            notes.append(
                NoteMessage(
                    code="dp_architecture_updated",
                    message="The architecture diagram asset will be updated.",
                )
            )

    if command.patch.additional_info is not None:
        block = extract_managed_block(
            updated_content, config.dp_additional_info_block_name
        )
        if block is None and config.strict_managed_blocks:
            warnings.append(
                WarningMessage(
                    code="missing_dp_additional_info_block",
                    message=(
                        "The target page does not contain the managed additional info block, "
                        "so the additional info patch was skipped."
                    ),
                )
            )
        else:
            current_markdown = (
                parse_additional_info_block(block.body) if block else None
            )
            merged_markdown = merge_additional_info_patch(
                current_markdown,
                command.patch.additional_info,
            )
            additional_info_asset_plan = plan_additional_info_asset_operations(
                merged_markdown,
                command.patch.additional_info.assets,
                available_asset_keys=available_asset_keys,
                parent_document_ref=dp_doc.ref,
                reason=(
                    "Upload an asset referenced from the updated additional info section "
                    "of the Data Product page"
                ),
            )
            warnings.extend(additional_info_asset_plan.warnings)
            if additional_info_asset_plan.blocking_warnings:
                warnings.extend(additional_info_asset_plan.blocking_warnings)
            else:
                asset_operations.extend(additional_info_asset_plan.operations)
                (
                    updated_content,
                    additional_info_changed,
                    additional_info_warning,
                ) = update_additional_info_block(
                    updated_content,
                    config.dp_additional_info_block_name,
                    command.patch.additional_info,
                    strict=config.strict_managed_blocks,
                    resolved_markdown=merged_markdown,
                )
                if additional_info_warning:
                    warnings.append(additional_info_warning)
                if additional_info_changed or additional_info_asset_plan.operations:
                    notes.append(
                        NoteMessage(
                            code="dp_additional_info_updated",
                            message=(
                                "The managed additional info section and its referenced "
                                "assets will be updated."
                            ),
                        )
                    )

    if updated_content == dp_doc.content:
        if asset_operations:
            return ChangeSet(
                plugin_id=manifest.plugin_id,
                operations=asset_operations,
                warnings=warnings,
                notes=notes,
            )
        notes.append(
            NoteMessage(
                code="no_changes",
                message="The requested patch did not produce effective managed-content changes.",
            )
        )
        return ChangeSet(
            plugin_id=manifest.plugin_id,
            warnings=warnings,
            notes=notes,
        )

    return ChangeSet(
        plugin_id=manifest.plugin_id,
        operations=asset_operations
        + [
            UpdateDocumentOperation(
                ref=dp_doc.ref,
                new_content=updated_content,
                expected_version=dp_doc.version,
                reason="Update the managed sections of the Data Product page.",
            )
        ],
        warnings=warnings,
        notes=notes,
    )
