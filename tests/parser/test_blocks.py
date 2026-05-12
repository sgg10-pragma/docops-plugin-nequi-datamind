import pytest

from data_products.parser.blocks import (
    extract_managed_block,
    parse_managed_block_attributes,
    replace_or_append_managed_block,
)


def test_parse_managed_block_attributes_parses_key_value_pairs() -> None:
    attributes = parse_managed_block_attributes(" format=markdown source=generator")

    assert attributes == {"format": "markdown", "source": "generator"}


def test_replace_or_append_managed_block_keeps_attribute_markers() -> None:
    content = (
        "# Inventario\n\n"
        "<!-- managed:inventory:start format=table -->\n"
        "| Nombre |\n| --- |\n| Legacy |\n"
        "<!-- managed:inventory:end -->\n"
    )

    updated = replace_or_append_managed_block(
        content,
        "inventory",
        "| Nombre |\n| --- |\n| Rewards |",
    )
    block = extract_managed_block(updated, "inventory")

    assert block is not None
    assert block.attributes == {"format": "table"}
    assert "Rewards" in block.body


def test_replace_or_append_managed_block_appends_new_block_with_format() -> None:
    updated = replace_or_append_managed_block(
        "# Title",
        "summary",
        "Generated summary",
        block_format="markdown",
    )

    assert "<!-- managed:summary:start format=markdown -->" in updated
    assert updated.endswith("<!-- managed:summary:end -->\n")


def test_replace_or_append_managed_block_raises_when_missing_and_append_disabled() -> (
    None
):
    with pytest.raises(ValueError, match="Managed block 'summary' was not found"):
        replace_or_append_managed_block(
            "# Title",
            "summary",
            "Generated summary",
            append_if_missing=False,
        )
