import pytest
from pydantic import ValidationError

from data_products.models import (
    DEFAULT_PURPOSE,
    DataProductsConfig,
    DataProductsInput,
)


@pytest.mark.parametrize(
    ("command_type", "expected_type"),
    [
        ("create_tribe", "create_tribe"),
        ("create_dp", "create_dp"),
        ("update_dp", "update_dp"),
    ],
)
def test_input_discriminates_supported_command_types(
    command_type: str,
    expected_type: str,
    make_dp_page,
) -> None:
    if command_type == "create_tribe":
        payload = {"command": {"type": command_type, "tribe_name": "Core"}}
    elif command_type == "create_dp":
        payload = {
            "command": {
                "type": command_type,
                "tribe_page_alias": "tribe_page",
                "status": "🟢Activo",
                "platform": "MESH",
                "page": make_dp_page().model_dump(by_alias=True),
            }
        }
    else:
        payload = {
            "command": {
                "type": command_type,
                "dp_page_alias": "dp_page",
                "patch": {"info": {"frequency": "Semanal"}},
            }
        }

    validated = DataProductsInput.model_validate(payload)

    assert validated.command.type == expected_type


def test_create_tribe_uses_default_purpose() -> None:
    validated = DataProductsInput.model_validate(
        {"command": {"type": "create_tribe", "tribe_name": "Core"}}
    )

    assert validated.command.purpose == DEFAULT_PURPOSE


def test_config_defaults_expose_expected_templates_and_block_names() -> None:
    config = DataProductsConfig()

    assert config.tribe_template_path.endswith("dataproducts-new-tribe-page.jinja")
    assert config.dp_template_path.endswith("dataproducts-new-dp-page.jinja")
    assert config.inventory_block_name == "inventory"
    assert config.dp_info_block_name == "dp-info"
    assert config.dp_additional_info_block_name == "dp-additional-info"
    assert config.default_link_strategy == "parent_remote_url"
    assert config.strict_managed_blocks is True


def test_config_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        DataProductsConfig.model_validate({"unknown": "value"})
