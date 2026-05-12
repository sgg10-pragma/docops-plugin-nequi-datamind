import pytest
from pydantic import ValidationError

from data_products.models import DataProductsConfig, DataProductsInput
from data_products.plugin.helpers.validation import validate_config, validate_input


def test_validate_config_accepts_dict_and_model_instance() -> None:
    validated_from_dict = validate_config({})
    validated_from_model = validate_config(DataProductsConfig())

    assert isinstance(validated_from_dict, DataProductsConfig)
    assert isinstance(validated_from_model, DataProductsConfig)


def test_validate_input_accepts_model_dump_like_objects(make_dp_page) -> None:
    payload = DataProductsInput.model_validate(
        {
            "command": {
                "type": "create_dp",
                "tribe_page_alias": "tribe_page",
                "status": "🟢Activo",
                "platform": "MESH",
                "page": make_dp_page().model_dump(by_alias=True),
            }
        }
    )

    assert validate_input(payload) == payload


def test_validate_input_raises_for_invalid_payload() -> None:
    with pytest.raises(ValidationError):
        validate_input({"command": {"type": "create_dp"}})
