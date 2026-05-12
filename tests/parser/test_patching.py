from data_products.models import (
    DataProductAdditionalInfoPatch,
    DataProductDagRow,
    DataProductDagRowKey,
    DataProductDagRowPatch,
    DataProductDagTablePatch,
    DataProductInfo,
    DataProductInfoPatch,
    DataProductOutput,
    DataProductOutputRowKey,
    DataProductOutputTablePatch,
)
from data_products.parser.patching import (
    apply_dag_table_patch,
    apply_output_table_patch,
    merge_additional_info_patch,
    merge_info_patch,
)


def test_merge_info_patch_clears_none_values_to_defaults() -> None:
    current = DataProductInfo(
        description="Modelo de comisiones.",
        frequency="Diario",
        execution_date="Todos los dias",
        execution_time="02:00 AM",
        sources=["transactions"],
        components=["dag_commissions"],
        developer="Data Mind",
    )
    patch = DataProductInfoPatch(sources=None, developer=None)

    merged = merge_info_patch(current, patch)

    assert merged.sources == []
    assert merged.developer == ""
    assert merged.frequency == "Diario"


def test_merge_additional_info_patch_preserves_current_when_only_assets_are_declared(
    asset_definition,
) -> None:
    patch = DataProductAdditionalInfoPatch(
        assets={"main-flow": asset_definition("./assets/main-flow.png")}
    )

    assert (
        merge_additional_info_patch("![Main Flow](asset://main-flow)", patch)
        == "![Main Flow](asset://main-flow)"
    )


def test_apply_output_table_patch_reports_missing_updates_and_deletes() -> None:
    rows = [
        DataProductOutput(
            domain="finance",
            subdomain="commissions",
            schema="curated",
            table_name="commissions_daily",
            description="Version inicial.",
            partitioning="execution_date",
        )
    ]
    patch = DataProductOutputTablePatch(
        delete=[DataProductOutputRowKey(schema="analytics", table_name="missing")],
        update=[
            {
                "schema": "analytics",
                "table_name": "missing",
                "description": "No existe",
            }
        ],
        append=[
            DataProductOutput(
                domain="finance",
                subdomain="commissions",
                schema="analytics",
                table_name="commissions_monthly",
                description="Tabla mensual.",
                partitioning="month_id",
            )
        ],
    )

    updated_rows, missing_updates, missing_deletes = apply_output_table_patch(
        rows, patch
    )

    assert len(updated_rows) == 2
    assert len(missing_updates) == 1
    assert len(missing_deletes) == 1


def test_apply_dag_table_patch_supports_replace_delete_update_and_append() -> None:
    rows = [
        DataProductDagRow(
            name="dag_a",
            documentation_link="https://example.test/a",
            lifespan_link="https://example.test/a-life",
        )
    ]
    patch = DataProductDagTablePatch(
        update=[DataProductDagRowPatch(name="dag_a", documentation_link=None)],
        append=[
            DataProductDagRow(
                name="dag_b",
                documentation_link="https://example.test/b",
                lifespan_link="https://example.test/b-life",
            )
        ],
        delete=[DataProductDagRowKey(name="missing")],
    )

    updated_rows, missing_updates, missing_deletes = apply_dag_table_patch(rows, patch)

    assert len(updated_rows) == 2
    assert updated_rows[0].documentation_link == ""
    assert len(missing_updates) == 0
    assert len(missing_deletes) == 1
