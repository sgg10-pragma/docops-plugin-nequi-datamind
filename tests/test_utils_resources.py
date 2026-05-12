import pytest

from data_products.utils import PackageResourceProvider


def test_package_resource_provider_lists_templates() -> None:
    provider = PackageResourceProvider("data_products")

    assert provider.has("resources/templates/dataproducts-new-dp-page.jinja") is True
    assert provider.has("resources/templates/dataproducts-new-tribe-page.jinja") is True
    assert provider.list("resources/templates") == [
        "resources/templates/dataproducts-new-dp-page.jinja",
        "resources/templates/dataproducts-new-tribe-page.jinja",
    ]


def test_package_resource_provider_lists_example_inputs() -> None:
    provider = PackageResourceProvider("data_products")

    assert provider.has("resources/examples/create_tribe_input.yaml") is True
    assert provider.has("resources/examples/create_dp_input.yaml") is True
    assert provider.has("resources/examples/update_dp_input.yaml") is True
    assert provider.list("resources/examples") == [
        "resources/examples/create_dp_input.yaml",
        "resources/examples/create_tribe_input.yaml",
        "resources/examples/update_dp_input.yaml",
    ]


def test_package_resource_provider_reads_text_and_bytes() -> None:
    provider = PackageResourceProvider("data_products")

    assert provider.read_text("resources/examples/create_dp_input.yaml").startswith(
        "command:"
    )
    assert provider.read_bytes("resources/examples/create_dp_input.yaml").startswith(
        b"command:"
    )


def test_package_resource_provider_rejects_invalid_paths() -> None:
    provider = PackageResourceProvider("data_products")

    with pytest.raises(ValueError, match="must not traverse parent directories"):
        provider.read_text("../secret.txt")

    assert provider.has("/etc/passwd") is False
