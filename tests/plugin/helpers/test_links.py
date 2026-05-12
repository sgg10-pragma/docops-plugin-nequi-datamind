from data_products.plugin.helpers.links import (
    derive_child_path,
    replace_page_path,
    resolve_documentation_target,
)


def test_replace_page_path_preserves_other_query_parameters() -> None:
    updated = replace_page_path(
        "https://example.test/wiki?project=core&pagePath=/old&view=1",
        "/Core/modelo de comisiones",
    )

    assert "project=core" in updated
    assert "view=1" in updated
    assert "pagePath=/Core/modelo%20de%20comisiones" in updated


def test_derive_child_path_returns_none_when_parent_path_missing(
    ref, tribe_doc
) -> None:
    missing_path_doc = tribe_doc.model_copy(
        update={"ref": ref("/").model_copy(update={"locator": {}})}
    )

    assert derive_child_path(missing_path_doc, "dp-a") is None


def test_resolve_documentation_target_prefers_explicit_path(tribe_doc) -> None:
    target, notes, warnings = resolve_documentation_target(
        config=type("Config", (), {"default_link_strategy": "parent_remote_url"})(),
        command=type(
            "Command",
            (),
            {"documentation_path": "/explicit", "link_strategy": None},
        )(),
        tribe_doc=tribe_doc,
        child_title="modelo de comisiones",
    )

    assert target == "/explicit"
    assert notes == []
    assert warnings == []


def test_resolve_documentation_target_uses_remote_url_by_default(tribe_doc) -> None:
    target, notes, warnings = resolve_documentation_target(
        config=type("Config", (), {"default_link_strategy": "parent_remote_url"})(),
        command=type(
            "Command",
            (),
            {"documentation_path": None, "link_strategy": None},
        )(),
        tribe_doc=tribe_doc,
        child_title="modelo de comisiones",
    )

    assert target is not None
    assert "pagePath=/Core/modelo%20de%20comisiones" in target
    assert [note.code for note in notes] == [
        "documentation_link_derived_from_remote_url"
    ]
    assert warnings == []


def test_resolve_documentation_target_warns_when_parent_path_missing(
    tribe_doc, ref
) -> None:
    pathless_doc = tribe_doc.model_copy(
        update={"ref": ref("/").model_copy(update={"locator": {}})}
    )

    target, notes, warnings = resolve_documentation_target(
        config=type("Config", (), {"default_link_strategy": "derived_child_path"})(),
        command=type(
            "Command",
            (),
            {"documentation_path": None, "link_strategy": "derived_child_path"},
        )(),
        tribe_doc=pathless_doc,
        child_title="modelo de comisiones",
    )

    assert target is None
    assert notes == []
    assert [warning.code for warning in warnings] == ["missing_parent_path"]
