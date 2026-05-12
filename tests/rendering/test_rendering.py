import pytest
from jinja2 import UndefinedError

from data_products.rendering import (
    render_dp_architecture_block,
    render_new_dp_page,
    render_new_tribe_page,
    render_template,
)


def test_render_new_tribe_page_renders_seed_inventory(resources, tribe_command) -> None:
    content = render_new_tribe_page(
        resources,
        "resources/templates/dataproducts-new-tribe-page.jinja",
        tribe_command,
    )

    assert "# 🏛️ Inventario de Modelos - Tribu Core" in content
    assert "| 1 | Modelo de comisiones | 🟢Activo | MESH |" in content
    assert "[Ver Documentación](https://example.test/wiki/comisiones)" in content


def test_render_new_dp_page_renders_managed_sections_and_additional_info(
    resources,
    dp_page,
) -> None:
    content = render_new_dp_page(
        resources,
        "resources/templates/dataproducts-new-dp-page.jinja",
        dp_page,
    )

    assert "<!-- managed:dp-info:start format=markdown -->" in content
    assert "<!-- managed:dp-additional-info:start format=markdown -->" in content
    assert "asset://main-flow" in content
    assert "| 1 | finance | commissions | curated | commissions_daily |" in content
    assert "[Documentación](https://example.test/dag-docs)" in content
    assert "![Arquitectura de referencia](asset://arch_diagram)" in content


def test_render_template_uses_strict_variables() -> None:
    class FakeResources:
        @staticmethod
        def read_text(relative_path: str) -> str:
            assert relative_path == "inline"
            return "Hello {{ name }}"

    with pytest.raises(UndefinedError):
        render_template(FakeResources(), "inline", {})


def test_render_dp_architecture_block_uses_default_asset_key() -> None:
    assert render_dp_architecture_block().endswith("(asset://arch_diagram)")
