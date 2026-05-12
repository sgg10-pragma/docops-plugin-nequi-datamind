from nequi_datamind.models import CreateDpCommand, NequiDataMindConfig, UpdateDpCommand
from nequi_datamind.plugin.helpers.assets import (
    extract_asset_image_keys,
    plan_additional_info_asset_operations,
    resolve_create_dp_architecture_asset,
    resolve_update_dp_architecture_asset,
)


def test_extract_asset_image_keys_ignores_code_and_non_images() -> None:
    markdown = """
![Main Flow](asset://main-flow)

`![Code Sample](asset://inline-code)`

```md
![Ignored](asset://fenced-code)
```

<img src="asset://quality-chart" alt="Quality Chart" />
[Not an image](asset://link-target)
"""

    assert extract_asset_image_keys(markdown) == {"main-flow", "quality-chart"}


def test_plan_additional_info_assets_uploads_only_referenced_keys(asset_definition) -> None:
    plan = plan_additional_info_asset_operations(
        "![Main Flow](asset://main-flow)",
        {
            "main-flow": asset_definition("./assets/main-flow.png"),
            "unused-chart": asset_definition("./assets/unused-chart.png"),
        },
        reason="Upload test additional-info asset",
    )

    assert not plan.blocking_warnings
    assert [operation.asset_key for operation in plan.operations] == ["main-flow"]
    assert [warning.code for warning in plan.warnings] == [
        "additional_info_assets_not_referenced"
    ]


def test_plan_additional_info_assets_reports_invalid_and_missing_refs(asset_definition) -> None:
    plan = plan_additional_info_asset_operations(
        """
![Missing](asset://missing-key)
![Invalid](asset://Invalid-Key)
""",
        {"arch_diagram": asset_definition("./assets/arch.png")},
        reason="Upload test additional-info asset",
    )

    assert not plan.operations
    assert {warning.code for warning in plan.blocking_warnings} == {
        "additional_info_asset_refs_invalid",
        "additional_info_asset_keys_reserved",
        "additional_info_asset_refs_missing",
    }


def test_plan_additional_info_assets_accepts_already_available_keys() -> None:
    plan = plan_additional_info_asset_operations(
        "![Arquitectura](asset://arch_diagram)",
        {},
        available_asset_keys={"arch_diagram"},
        reason="Upload test additional-info asset",
    )

    assert plan.operations == []
    assert plan.warnings == []
    assert plan.blocking_warnings == []
    assert plan.referenced_keys == {"arch_diagram"}


def test_resolve_create_dp_architecture_asset_prefers_command_asset(
    make_dp_page,
    asset_definition,
) -> None:
    config = NequiDataMindConfig(
        default_dp_assets={
            "arch_diagram": {
                "source": {
                    "kind": "local_file",
                    "path": "./assets/default.png",
                    "relative_to": "input_dir",
                },
                "media_type": "image/png",
            }
        }
    )
    command = CreateDpCommand(
        tribe_page_alias="tribe_page",
        status="🟢Activo",
        platform="MESH",
        page=make_dp_page(
            assets={"arch_diagram": asset_definition("./assets/command.png")}
        ),
    )

    asset = resolve_create_dp_architecture_asset(config, command)

    assert asset.source.path == "./assets/command.png"


def test_resolve_update_dp_architecture_asset_reads_patch(asset_definition) -> None:
    command = UpdateDpCommand(
        dp_page_alias="dp_page",
        patch={
            "assets": {"arch_diagram": asset_definition("./assets/updated.png")}
        },
    )

    asset = resolve_update_dp_architecture_asset(command)

    assert asset is not None
    assert asset.source.path == "./assets/updated.png"
