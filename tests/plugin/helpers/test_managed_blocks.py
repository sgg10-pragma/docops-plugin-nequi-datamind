from data_products.models import DataProductAdditionalInfoPatch, DataProductInfoPatch
from data_products.plugin.helpers.managed_blocks import (
    update_additional_info_block,
    update_architecture_block,
    update_info_block,
)


def test_update_info_block_updates_existing_managed_content(dp_doc) -> None:
    new_content, changed, warning = update_info_block(
        dp_doc.content,
        "dp-info",
        DataProductInfoPatch(frequency="Semanal"),
        strict=True,
    )

    assert changed is True
    assert warning is None
    assert "- **Frecuencia:** Semanal" in new_content


def test_update_architecture_block_warns_in_strict_mode_and_appends_in_non_strict() -> (
    None
):
    missing_block_content = "# DP Page\n"

    strict_content, strict_changed, strict_warning = update_architecture_block(
        missing_block_content,
        "dp-architecture",
        strict=True,
    )
    relaxed_content, relaxed_changed, relaxed_warning = update_architecture_block(
        missing_block_content,
        "dp-architecture",
        strict=False,
    )

    assert strict_content == missing_block_content
    assert strict_changed is False
    assert (
        strict_warning is not None
        and strict_warning.code == "missing_dp_architecture_block"
    )
    assert relaxed_changed is True
    assert relaxed_warning is None
    assert "asset://arch_diagram" in relaxed_content


def test_update_additional_info_block_appends_in_non_strict_and_skips_empty_content() -> (
    None
):
    content, changed, warning = update_additional_info_block(
        "# DP Page\n",
        "dp-additional-info",
        DataProductAdditionalInfoPatch(markdown_content="## Notes\n- Punto"),
        strict=False,
    )
    skipped_content, skipped_changed, skipped_warning = update_additional_info_block(
        "# DP Page\n",
        "dp-additional-info",
        DataProductAdditionalInfoPatch(markdown_content=None),
        strict=False,
    )

    assert changed is True
    assert warning is None
    assert "## Notes" in content
    assert skipped_content == "# DP Page\n"
    assert skipped_changed is False
    assert skipped_warning is None
