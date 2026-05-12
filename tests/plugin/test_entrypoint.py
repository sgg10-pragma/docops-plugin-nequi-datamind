from wikiops_sdk.domain import ChangeSet, CreateChildDocumentOperation

from nequi_datamind.models import NequiDataMindConfig, NequiDataMindInput


def test_plugin_manifest_is_pinned_to_current_api(plugin) -> None:
    assert plugin.manifest.plugin_id == "nequi.datamind"
    assert plugin.manifest.plugin_api_version is not None


def test_plugin_exposes_config_and_input_models(plugin) -> None:
    assert plugin.get_config_model() is NequiDataMindConfig
    assert plugin.get_input_model() is NequiDataMindInput


def test_required_ref_aliases_validates_and_delegates(plugin, make_dp_page) -> None:
    aliases = plugin.required_ref_aliases(
        {},
        {
            "command": {
                "type": "create_dp",
                "tribe_page_alias": "tribe_page",
                "status": "🟢Activo",
                "platform": "MESH",
                "page": make_dp_page().model_dump(by_alias=True),
            }
        },
    )

    assert aliases == {"tribe_page"}


def test_plugin_plan_builds_changeset_for_create_tribe(
    plugin,
    execution_context,
    ref,
) -> None:
    ctx = execution_context(
        refs={"docs_root": ref("/Documentacion")},
        input_data={
            "command": {
                "type": "create_tribe",
                "tribe_name": "Core",
                "parent_alias": "docs_root",
            }
        },
    )

    changeset = plugin.plan(ctx)

    assert isinstance(changeset, ChangeSet)
    assert len(changeset.operations) == 1
    assert isinstance(changeset.operations[0], CreateChildDocumentOperation)
