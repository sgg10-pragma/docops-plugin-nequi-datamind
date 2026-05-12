import pytest

from nequi_datamind.utils import PackageResourceProvider


def test_package_resource_provider_lists_templates() -> None:
    provider = PackageResourceProvider("nequi_datamind")

    assert provider.has("resources/templates/datamind-new-dp-page.jinja") is True
    assert provider.has("resources/templates/datamind-new-tribe-page.jinja") is True
    assert provider.list("resources/templates") == [
        "resources/templates/datamind-new-dp-page.jinja",
        "resources/templates/datamind-new-tribe-page.jinja",
    ]


def test_package_resource_provider_lists_example_inputs() -> None:
    provider = PackageResourceProvider("nequi_datamind")

    assert provider.has("resources/examples/create_tribe_input.yaml") is True
    assert provider.has("resources/examples/create_dp_input.yaml") is True
    assert provider.has("resources/examples/update_dp_input.yaml") is True
    assert provider.list("resources/examples") == [
        "resources/examples/create_dp_input.yaml",
        "resources/examples/create_tribe_input.yaml",
        "resources/examples/update_dp_input.yaml",
    ]


def test_package_resource_provider_reads_text_and_bytes() -> None:
    provider = PackageResourceProvider("nequi_datamind")

    assert provider.read_text("resources/examples/create_dp_input.yaml").startswith(
        "command:"
    )
    assert provider.read_bytes("resources/examples/create_dp_input.yaml").startswith(
        b"command:"
    )


def test_package_resource_provider_rejects_invalid_paths() -> None:
    provider = PackageResourceProvider("nequi_datamind")

    with pytest.raises(ValueError, match="must not traverse parent directories"):
        provider.read_text("../secret.txt")

    assert provider.has("/etc/passwd") is False
