from wikiops_sdk.contracts import PluginManifest, PluginResourceProvider
from wikiops_sdk.domain import (
    ChangeSet,
    CreateChildDocumentOperation,
    ExecutionContext,
    NoteMessage,
    WarningMessage,
)

from nequi_datamind.models import CreateTribeCommand, NequiDataMindConfig
from nequi_datamind.rendering import render_new_tribe_page


def required_ref_aliases(
    config: NequiDataMindConfig,
    command: CreateTribeCommand,
) -> set[str]:
    """Return the reference aliases required to execute this plan.

    The create-tribe flow needs the parent reference alias where the new tribe
    page will be created as a child document.

    Args:
        config: Plugin configuration with a default parent alias fallback.
        command: Create-tribe command that may include an explicit parent alias.

    Returns:
        A set containing the resolved parent alias, or an empty set when no
        parent alias can be resolved from command or config.

    Examples:
        >>> required_ref_aliases(config=None, command=None)  # doctest: +SKIP
        {'tribes_root'}
    """
    parent_alias = command.parent_alias or config.default_tribe_parent_alias
    return {parent_alias} if parent_alias else set()


def build_changeset(
    ctx: ExecutionContext,
    config: NequiDataMindConfig,
    command: CreateTribeCommand,
    *,
    resources: PluginResourceProvider,
    manifest: PluginManifest,
) -> ChangeSet:
    """Build the create-tribe ``ChangeSet``.

    This planner resolves the parent reference, renders the tribe page content,
    and creates a single child-document operation. When no parent alias is
    available, it returns a warning-only changeset.

    Args:
        ctx: Execution context containing resolved references by alias.
        config: Plugin configuration with defaults and template path.
        command: Create-tribe command payload.
        resources: Resource provider used to load the tribe page template.
        manifest: Plugin manifest used to set ``ChangeSet.plugin_id``.

    Returns:
        A ``ChangeSet`` that either:
        - contains one ``CreateChildDocumentOperation`` for the tribe page, or
        - contains warnings when planning cannot proceed due to missing
          parent alias.

    Examples:
        >>> build_changeset(ctx=None, config=None, command=None, resources=None, manifest=None)  # doctest: +SKIP
        ChangeSet(...)
    """
    parent_alias = command.parent_alias or config.default_tribe_parent_alias
    if not parent_alias:
        return ChangeSet(
            plugin_id=manifest.plugin_id,
            warnings=[
                WarningMessage(
                    code="missing_tribe_parent_alias",
                    message=(
                        "A parent alias is required to create a tribe page as a child "
                        "document, but none was provided."
                    ),
                )
            ],
        )

    parent_ref = ctx.refs[parent_alias]
    content = render_new_tribe_page(resources, config.tribe_template_path, command)

    notes: list[NoteMessage] = []
    if command.inventory:
        notes.append(
            NoteMessage(
                code="inventory_seeded",
                message="The new tribe page will be created with an initial inventory seed.",
            )
        )

    return ChangeSet(
        plugin_id=manifest.plugin_id,
        operations=[
            CreateChildDocumentOperation(
                parent_ref=parent_ref,
                child_title=command.tribe_name,
                child_content=content,
                reason="Create the tribe inventory page.",
            )
        ],
        notes=notes,
    )
