from typing import List

from wikiops_sdk.contracts import PluginManifest, PluginResourceProvider
from wikiops_sdk.domain import (
    ChangeSet,
    CreateChildDocumentOperation,
    ExecutionContext,
    NoteMessage,
    UpdateDocumentOperation,
    WarningMessage,
)

from nequi_datamind.models import (
    CreateDpCommand,
    DP_ARCHITECTURE_ASSET_KEY,
    InventoryRow,
    MarkdownLink,
    NequiDataMindConfig,
)
from nequi_datamind.parser import (
    extract_managed_block,
    parse_inventory_table,
    render_inventory_table,
    replace_or_append_managed_block,
    upsert_inventory_row,
)
from nequi_datamind.rendering import render_new_dp_page

from ..helpers.links import resolve_documentation_target
from ..helpers.assets import (
    plan_additional_info_asset_operations,
    plan_asset_operation,
    resolve_create_dp_architecture_asset,
)


def required_ref_aliases(
    config: NequiDataMindConfig,
    command: CreateDpCommand,
) -> set[str]:
    """Return the document reference aliases required by this plan.

    The create-DP flow needs the tribe page document loaded in the execution
    context to create the child page and update the inventory block.

    Args:
        config: Plugin configuration object. Included for signature consistency
            across plans, but not used for alias resolution in this flow.
        command: Create command containing the tribe page alias.

    Returns:
        A set with the single required alias: ``command.tribe_page_alias``.

    Examples:
        >>> # If command.tribe_page_alias is "tribe_main", this returns:
        >>> # {"tribe_main"}
        >>> required_ref_aliases(config=None, command=None)  # doctest: +SKIP
        {'tribe_main'}
    """
    del config
    return {command.tribe_page_alias}


def build_changeset(
    ctx: ExecutionContext,
    config: NequiDataMindConfig,
    command: CreateDpCommand,
    *,
    resources: PluginResourceProvider,
    manifest: PluginManifest,
) -> ChangeSet:
    """Build the create-DP plan as a ``ChangeSet``.

    This planner creates a child Data Product page, uploads the architecture
    asset, and updates the parent tribe inventory when possible.

    Args:
        ctx: Execution context containing resolved documents by alias.
        config: Plugin configuration controlling template paths, managed block
            behavior, link labeling, and strictness.
        command: Create-DP command payload with page content and inventory data.
        resources: Resource provider used to load markdown templates.
        manifest: Plugin manifest used to populate ``ChangeSet.plugin_id``.

    Returns:
        A ``ChangeSet`` with planned operations, notes, and warnings. The
        returned operations may be partial when inventory updates cannot be
        safely applied.

    Examples:
        >>> build_changeset(ctx=None, config=None, command=None, resources=None, manifest=None)  # doctest: +SKIP
        ChangeSet(...)
    """
    tribe_doc = ctx.documents[command.tribe_page_alias]
    child_title = command.child_title or command.page.name
    architecture_asset = resolve_create_dp_architecture_asset(config, command)
    if architecture_asset is None:
        return ChangeSet(
            plugin_id=manifest.plugin_id,
            warnings=[
                WarningMessage(
                    code="missing_dp_architecture_asset",
                    message=(
                        "A Data Product architecture diagram is required when creating a new DP page. "
                        "Provide command.page.assets.arch_diagram or configure default_dp_assets.arch_diagram."
                    ),
                )
            ],
        )

    warnings: List[WarningMessage] = []
    notes: List[NoteMessage] = []
    additional_info = command.page.additional_info
    additional_info_asset_plan = plan_additional_info_asset_operations(
        additional_info.markdown_content if additional_info else "",
        additional_info.assets if additional_info else None,
        available_asset_keys={DP_ARCHITECTURE_ASSET_KEY},
        reason=(
            "Upload an asset referenced from the additional info section of the new "
            "Data Product page"
        ),
    )
    warnings.extend(additional_info_asset_plan.blocking_warnings)
    warnings.extend(additional_info_asset_plan.warnings)
    if additional_info_asset_plan.blocking_warnings:
        return ChangeSet(plugin_id=manifest.plugin_id, warnings=warnings)

    child_content = render_new_dp_page(resources, config.dp_template_path, command.page)
    operations = [
        plan_asset_operation(
            asset_key=DP_ARCHITECTURE_ASSET_KEY,
            asset_definition=architecture_asset,
            reason="Upload the architecture diagram for the new Data Product page.",
        ),
        *additional_info_asset_plan.operations,
        CreateChildDocumentOperation(
            parent_ref=tribe_doc.ref,
            child_title=child_title,
            child_content=child_content,
            reason="Create the child Data Product page.",
        ),
    ]

    documentation_target, link_notes, link_warnings = resolve_documentation_target(
        config, command, tribe_doc, child_title
    )
    notes.extend(link_notes)
    warnings.extend(link_warnings)

    inventory_block = extract_managed_block(
        tribe_doc.content, config.inventory_block_name
    )
    if inventory_block is None and config.strict_managed_blocks:
        warnings.append(
            WarningMessage(
                code="missing_inventory_block",
                message=(
                    "The tribe page does not contain the managed inventory block, so the "
                    "child page will be created but the central inventory will not be updated."
                ),
            )
        )
        return ChangeSet(
            plugin_id=manifest.plugin_id,
            operations=operations,
            warnings=warnings,
            notes=notes,
        )

    try:
        existing_rows = (
            parse_inventory_table(inventory_block.body) if inventory_block else []
        )
    except ValueError as exc:
        warnings.append(
            WarningMessage(
                code="inventory_parse_failed",
                message=(
                    "The tribe inventory block could not be parsed, so only the child page "
                    f"creation was planned: {exc}"
                ),
            )
        )
        return ChangeSet(
            plugin_id=manifest.plugin_id,
            operations=operations,
            warnings=warnings,
            notes=notes,
        )

    inventory_row = InventoryRow(
        name=command.inventory_name or command.page.name,
        status=command.status,
        platform=command.platform,
        description=command.page.info.description,
        frequency=command.page.info.frequency,
        execution_date=command.page.info.execution_date,
        execution_time=command.page.info.execution_time,
        service_id=command.page.service_id,
        documentation_link=(
            MarkdownLink(
                label=command.documentation_link_label
                or config.default_documentation_link_label,
                target=documentation_target,
            )
            if documentation_target
            else None
        ),
    )
    updated_rows, replaced_count = upsert_inventory_row(existing_rows, inventory_row)
    if replaced_count > 1:
        warnings.append(
            WarningMessage(
                code="duplicate_inventory_rows_replaced",
                message=(
                    "Multiple tribe inventory rows matched the Data Product name; they will "
                    "be consolidated into a single updated row."
                ),
                details={"name": inventory_row.name},
            )
        )

    new_table = render_inventory_table(updated_rows)
    new_content = replace_or_append_managed_block(
        tribe_doc.content,
        config.inventory_block_name,
        new_table,
        block_format="table",
        append_if_missing=not config.strict_managed_blocks,
    )
    operations.append(
        UpdateDocumentOperation(
            ref=tribe_doc.ref,
            new_content=new_content,
            expected_version=tribe_doc.version,
            reason="Insert or update the Data Product row in the tribe inventory.",
        )
    )
    return ChangeSet(
        plugin_id=manifest.plugin_id,
        operations=operations,
        warnings=warnings,
        notes=notes,
    )
