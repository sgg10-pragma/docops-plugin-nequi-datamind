from nequi_datamind.models import MarkdownLink
from nequi_datamind.parser.markdown import (
    _normalize_header,
    parse_markdown_link,
    parse_markdown_table,
    render_markdown_link,
)


def test_parse_markdown_link_handles_markdown_plain_text_and_empty_values() -> None:
    assert parse_markdown_link("[Docs](/docs)") == MarkdownLink(
        label="Docs", target="/docs"
    )
    assert parse_markdown_link("Just text") == MarkdownLink(
        label="Just text", target="Just text"
    )
    assert parse_markdown_link("   ") is None


def test_render_markdown_link_handles_none() -> None:
    assert render_markdown_link(None) == ""


def test_parse_markdown_table_normalizes_headers() -> None:
    table = (
        "| Índice | Descripción |\n"
        "| --- | --- |\n"
        "| 1 | Comisiones |"
    )

    assert parse_markdown_table(table) == [{"Indice": "1", "Descripcion": "Comisiones"}]


def test_normalize_header_removes_accents() -> None:
    assert _normalize_header("Descripción") == "Descripcion"
