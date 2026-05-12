from wikiops_sdk.domain import CreateChildDocumentOperation

from nequi_datamind.models import CreateTribeCommand, NequiDataMindConfig
from nequi_datamind.plugin.plans import create_tribe


def test_create_tribe_builds_child_page_and_inventory_note(
    execution_context,
    plugin,
    ref,
    resources,
    tribe_command,
) -> None:
    ctx = execution_context(refs={"docs_root": ref("/Documentacion")})
    command = tribe_command.model_copy(update={"parent_alias": "docs_root"})

    changeset = create_tribe.build_changeset(
        ctx,
        NequiDataMindConfig(),
        command,
        resources=resources,
        manifest=plugin.manifest,
    )

    assert len(changeset.operations) == 1
    assert isinstance(changeset.operations[0], CreateChildDocumentOperation)
    assert changeset.operations[0].child_title == "Core"
    assert [note.code for note in changeset.notes] == ["inventory_seeded"]


def test_create_tribe_returns_warning_when_parent_alias_is_missing(
    execution_context,
    plugin,
    resources,
) -> None:
    changeset = create_tribe.build_changeset(
        execution_context(),
        NequiDataMindConfig(),
        CreateTribeCommand(tribe_name="Core"),
        resources=resources,
        manifest=plugin.manifest,
    )

    assert changeset.operations == []
    assert [warning.code for warning in changeset.warnings] == [
        "missing_tribe_parent_alias"
    ]
