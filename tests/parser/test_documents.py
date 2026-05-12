from data_products.parser.documents import parse_dp_page, parse_tribe_page


def test_parse_tribe_page_extracts_inventory_and_heading_fields(tribe_doc) -> None:
    page = parse_tribe_page(tribe_doc.content)

    assert page.tribe_name == "Core"
    assert page.cell_name == "Data Mind"
    assert page.purpose is not None
    assert len(page.inventory) == 1
    assert page.inventory[0].name == "Modelo de comisiones"
    assert set(page.blocks) == {"inventory"}


def test_parse_dp_page_extracts_sections_and_blocks(dp_doc) -> None:
    page = parse_dp_page(dp_doc.content)

    assert page.name == "Modelo De Comisiones"
    assert page.service_id == "NE001"
    assert page.github_link == "https://github.com/<user|company>/modelo-comisiones"
    assert page.info is not None
    assert page.info.frequency == "Diario"
    assert page.additional_info is not None
    assert "asset://main-flow" in page.additional_info
    assert len(page.outputs) == 1
    assert len(page.dags) == 1
    assert set(page.blocks) == {
        "dp-info",
        "dp-outputs",
        "dp-dags-docs",
        "dp-additional-info",
    }


def test_parse_dp_page_handles_missing_blocks() -> None:
    page = parse_dp_page("Name: <b>DP Payments</b>")

    assert page.name == "DP Payments"
    assert page.info is None
    assert page.additional_info is None
    assert page.outputs == []
    assert page.dags == []
    assert page.blocks == {}
