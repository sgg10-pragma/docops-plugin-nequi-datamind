from docops_sdk.domain import PutAssetOperation, UpdateDocumentOperation

from data_products.models import DataProductsConfig, UpdateDpCommand
from data_products.plugin.plans import update_dp


def test_update_dp_changes_only_managed_info_section(
    execution_context,
    plugin,
    dp_doc,
) -> None:
    ctx = execution_context(
        documents={"dp_page": dp_doc},
        refs={"dp_page": dp_doc.ref},
    )
    command = UpdateDpCommand(
        dp_page_alias="dp_page",
        patch={"info": {"frequency": "Semanal"}},
    )

    changeset = update_dp.build_changeset(
        ctx,
        DataProductsConfig(),
        command,
        resources=plugin.resources,
        manifest=plugin.manifest,
    )

    assert len(changeset.operations) == 1
    operation = changeset.operations[0]
    assert isinstance(operation, UpdateDocumentOperation)
    assert "- **Frecuencia:** Semanal" in operation.new_content
    assert "asset://arch_diagram" in operation.new_content
    assert (
        '<a href="https://github.com/<user|company>/modelo-comisiones"'
        in operation.new_content
    )


def test_update_dp_replaces_architecture_diagram_without_changing_markdown(
    execution_context,
    plugin,
    dp_doc,
    asset_definition,
) -> None:
    ctx = execution_context(
        documents={"dp_page": dp_doc},
        refs={"dp_page": dp_doc.ref},
    )
    command = UpdateDpCommand(
        dp_page_alias="dp_page",
        patch={
            "assets": {"arch_diagram": asset_definition("./assets/updated-arch.png")}
        },
    )

    changeset = update_dp.build_changeset(
        ctx,
        DataProductsConfig(),
        command,
        resources=plugin.resources,
        manifest=plugin.manifest,
    )

    assert len(changeset.operations) == 1
    assert isinstance(changeset.operations[0], PutAssetOperation)
    assert changeset.operations[0].asset_key == "arch_diagram"


def test_update_dp_appends_missing_additional_info_block_in_non_strict_mode(
    execution_context,
    plugin,
    dp_doc,
    asset_definition,
) -> None:
    content_without_additional_info = dp_doc.content.replace(
        "<!-- managed:dp-additional-info:start format=markdown -->\n"
        "## Notas operativas\n"
        "![Flujo principal](asset://main-flow)\n\n"
        "![Arquitectura de referencia](asset://arch_diagram)\n"
        "<!-- managed:dp-additional-info:end -->\n\n",
        "",
    )
    stripped_doc = dp_doc.model_copy(
        update={"content": content_without_additional_info}
    )
    ctx = execution_context(
        plugin_config={"strict_managed_blocks": False},
        documents={"dp_page": stripped_doc},
        refs={"dp_page": stripped_doc.ref},
    )
    command = UpdateDpCommand(
        dp_page_alias="dp_page",
        patch={
            "additional_info": {
                "markdown_content": "![Backfill](asset://backfill-report)",
                "assets": {
                    "backfill-report": asset_definition("./assets/backfill-report.png")
                },
            }
        },
    )

    changeset = update_dp.build_changeset(
        ctx,
        DataProductsConfig(strict_managed_blocks=False),
        command,
        resources=plugin.resources,
        manifest=plugin.manifest,
    )

    assert len(changeset.operations) == 2
    assert isinstance(changeset.operations[0], PutAssetOperation)
    assert isinstance(changeset.operations[1], UpdateDocumentOperation)
    assert "asset://backfill-report" in changeset.operations[1].new_content


def test_update_dp_warns_when_declared_additional_info_assets_are_not_referenced(
    execution_context,
    plugin,
    dp_doc,
    asset_definition,
) -> None:
    ctx = execution_context(
        documents={"dp_page": dp_doc},
        refs={"dp_page": dp_doc.ref},
    )
    command = UpdateDpCommand(
        dp_page_alias="dp_page",
        patch={
            "additional_info": {
                "assets": {
                    "unused-chart": asset_definition("./assets/unused-chart.png")
                }
            }
        },
    )

    changeset = update_dp.build_changeset(
        ctx,
        DataProductsConfig(),
        command,
        resources=plugin.resources,
        manifest=plugin.manifest,
    )

    assert changeset.operations == []
    assert {warning.code for warning in changeset.warnings} == {
        "additional_info_assets_not_referenced"
    }
    assert [note.code for note in changeset.notes] == ["no_changes"]
