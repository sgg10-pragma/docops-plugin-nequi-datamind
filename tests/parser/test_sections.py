from data_products.models import (
    DataProductDagRow,
    DataProductInfo,
    DataProductOutput,
    DataProductOutputPatch,
    DataProductOutputTablePatch,
    InventoryRow,
)
from data_products.parser import apply_output_table_patch
from data_products.parser.sections import (
    parse_additional_info_block,
    parse_dags_table,
    parse_dp_info_block,
    parse_inventory_table,
    parse_outputs_table,
    render_additional_info_block,
    render_dags_table,
    render_dp_info_block,
    render_inventory_table,
    render_outputs_table,
    upsert_inventory_row,
)


def test_parse_inventory_table_ignores_blank_placeholder_row() -> None:
    table = (
        "| Índice | Nombre | Estado | Plataforma | Descripción | Frecuencia | Fecha de Ejecución | Hora | ServiceID | Link Documentación |\n"
        "|:---:|:---|:---:|:---:|:---|:---:|:---:|:---:|:---:|:---|\n"
        "|  |  |  |  |  |  |  |  |  |  |"
    )

    assert parse_inventory_table(table) == []


def test_render_inventory_table_sorts_rows_and_renders_placeholder_for_empty_input() -> (
    None
):
    rows = [
        InventoryRow(
            name="Zeta",
            status="🟢Activo",
            platform="MESH",
            description="Zeta row.",
            frequency="Diario",
            execution_date="Todos los dias",
            execution_time="02:00 AM",
            service_id="NE002",
        ),
        InventoryRow(
            name="Alpha",
            status="🟢Activo",
            platform="MESH",
            description="Alpha row.",
            frequency="Semanal",
            execution_date="Lunes",
            execution_time="03:00 AM",
            service_id="NE001",
        ),
    ]

    rendered = render_inventory_table(rows)
    empty_rendered = render_inventory_table([])

    assert "| 1 | Alpha |" in rendered
    assert "| 2 | Zeta |" in rendered
    assert empty_rendered.splitlines()[-1] == "|  |  |  |  |  |  |  |  |  |  |"


def test_upsert_inventory_row_consolidates_duplicate_names() -> None:
    current_rows = [
        InventoryRow(
            name="Modelo de comisiones",
            status="🟢Activo",
            platform="MESH",
            description="Legacy row.",
            frequency="Diario",
            execution_date="Todos los dias",
            execution_time="02:00 AM",
            service_id="NE001",
        ),
        InventoryRow(
            name=" modelo de comisiones ",
            status="🔴Detenido",
            platform="MESH",
            description="Duplicate row.",
            frequency="Semanal",
            execution_date="Viernes",
            execution_time="03:00 AM",
            service_id="NE001",
        ),
    ]
    replacement = current_rows[0].model_copy(update={"status": "🟡Revisar"})

    updated_rows, replaced_count = upsert_inventory_row(current_rows, replacement)

    assert replaced_count == 2
    assert len(updated_rows) == 1
    assert updated_rows[0].status == "🟡Revisar"


def test_dp_info_round_trip_preserves_lists() -> None:
    info = DataProductInfo(
        description="Modelo de comisiones para la tribu Core.",
        frequency="Diario",
        execution_date="Todos los dias",
        execution_time="02:00 AM",
        sources=["transactions", "accounts"],
        components=["dag_commissions"],
        developer="Data Mind",
    )

    rendered = render_dp_info_block(info)
    parsed = parse_dp_info_block(rendered)

    assert parsed == info


def test_outputs_and_dags_round_trip_preserve_values() -> None:
    outputs = [
        DataProductOutput(
            domain="finance",
            subdomain="commissions",
            schema="curated",
            table_name="commissions_daily",
            description="Comisiones diarias.",
            partitioning="execution_date",
        )
    ]
    dags = [
        DataProductDagRow(
            name="dag_commissions",
            documentation_link="https://example.test/dag-docs",
            lifespan_link="https://example.test/dag-life",
        )
    ]

    assert parse_outputs_table(render_outputs_table(outputs)) == outputs
    assert parse_dags_table(render_dags_table(dags)) == dags


def test_apply_output_table_patch_updates_single_field() -> None:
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
        update=[
            DataProductOutputPatch(
                schema="curated",
                table_name="commissions_daily",
                description="Version actualizada.",
            )
        ]
    )

    updated_rows, missing_updates, missing_deletes = apply_output_table_patch(
        rows, patch
    )

    assert missing_updates == []
    assert missing_deletes == []
    assert updated_rows[0].description == "Version actualizada."
    assert updated_rows[0].domain == "finance"


def test_additional_info_round_trip_trims_markdown() -> None:
    markdown = "\n## Notas\n- Punto 1\n"

    assert parse_additional_info_block(markdown) == "## Notas\n- Punto 1"
    assert render_additional_info_block(markdown) == "## Notas\n- Punto 1"
