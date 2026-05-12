from docops_sdk.domain import (
    CreateChildDocumentOperation,
    PutAssetOperation,
    UpdateDocumentOperation,
)

from data_products.models import CreateDpCommand, DataProductsConfig
from data_products.plugin.plans import create_dp


def test_create_dp_creates_child_page_uploads_assets_and_updates_inventory(
    execution_context,
    plugin,
    resources,
    tribe_doc,
    dp_page,
) -> None:
    ctx = execution_context(
        documents={"tribe_page": tribe_doc},
        refs={"tribe_page": tribe_doc.ref},
    )
    command = CreateDpCommand(
        tribe_page_alias="tribe_page",
        status="🟢Activo",
        platform="MESH",
        page=dp_page,
    )

    changeset = create_dp.build_changeset(
        ctx,
        DataProductsConfig(),
        command,
        resources=resources,
        manifest=plugin.manifest,
    )

    assert len(changeset.operations) == 4
    assert isinstance(changeset.operations[0], PutAssetOperation)
    assert changeset.operations[0].asset_key == "arch_diagram"
    assert isinstance(changeset.operations[1], PutAssetOperation)
    assert changeset.operations[1].asset_key == "main-flow"
    assert any(
        isinstance(op, CreateChildDocumentOperation) for op in changeset.operations
    )
    update_operation = next(
        op for op in changeset.operations if isinstance(op, UpdateDocumentOperation)
    )
    assert "modelo de comisiones" in update_operation.new_content
    assert "pagePath=/Core/modelo%20de%20comisiones" in update_operation.new_content


def test_create_dp_returns_partial_plan_when_inventory_block_is_missing_in_strict_mode(
    execution_context,
    plugin,
    resources,
    tribe_doc,
    dp_page,
) -> None:
    ctx = execution_context(
        documents={
            "tribe_page": tribe_doc.model_copy(
                update={"content": "# Core\nNo inventory."}
            )
        },
        refs={"tribe_page": tribe_doc.ref},
    )
    command = CreateDpCommand(
        tribe_page_alias="tribe_page",
        status="🟢Activo",
        platform="MESH",
        page=dp_page,
    )

    changeset = create_dp.build_changeset(
        ctx,
        DataProductsConfig(),
        command,
        resources=resources,
        manifest=plugin.manifest,
    )

    assert len(changeset.operations) == 3
    assert [warning.code for warning in changeset.warnings] == [
        "missing_inventory_block"
    ]


def test_create_dp_blocks_when_additional_info_references_missing_asset(
    execution_context,
    plugin,
    resources,
    tribe_doc,
    dp_page,
) -> None:
    invalid_page = dp_page.model_copy(
        update={
            "additional_info": dp_page.additional_info.model_copy(
                update={
                    "markdown_content": "![Missing](asset://missing-key)",
                    "assets": {},
                }
            )
        }
    )
    ctx = execution_context(
        documents={"tribe_page": tribe_doc},
        refs={"tribe_page": tribe_doc.ref},
    )
    command = CreateDpCommand(
        tribe_page_alias="tribe_page",
        status="🟢Activo",
        platform="MESH",
        page=invalid_page,
    )

    changeset = create_dp.build_changeset(
        ctx,
        DataProductsConfig(),
        command,
        resources=resources,
        manifest=plugin.manifest,
    )

    assert changeset.operations == []
    assert [warning.code for warning in changeset.warnings] == [
        "additional_info_asset_refs_missing"
    ]
