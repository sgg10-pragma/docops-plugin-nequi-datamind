import pytest
from pydantic import ValidationError

from data_products.models import (
    DataProductAdditionalInfo,
    DataProductInfo,
    DataProductOutput,
    DataProductPageCreate,
)


def test_data_product_output_accepts_schema_alias_and_serializes_by_alias() -> None:
    output = DataProductOutput(
        domain="finance",
        subdomain="commissions",
        schema="curated",
        table_name="commissions_daily",
        description="Comisiones diarias.",
        partitioning="execution_date",
    )

    assert output.schema_name == "curated"
    assert output.model_dump(by_alias=True)["schema"] == "curated"


def test_additional_info_defaults_assets_to_empty_dict() -> None:
    additional_info = DataProductAdditionalInfo(markdown_content="## Notes")

    assert additional_info.assets == {}


def test_page_create_allows_optional_additional_info_and_assets() -> None:
    page = DataProductPageCreate(
        name="modelo de comisiones",
        service_id="NE001",
        github_link="https://github.com/<user|company>/modelo-comisiones",
        info=DataProductInfo(
            description="Calcula comisiones.",
            frequency="Diario",
            execution_date="Todos los dias",
            execution_time="02:00 AM",
            sources=[],
            components=[],
            developer="Data Mind",
        ),
    )

    assert page.additional_info is None
    assert page.assets is None


def test_strict_models_reject_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        DataProductAdditionalInfo.model_validate(
            {"markdown_content": "## Notes", "unexpected": "value"}
        )
