import pytest

from nequi_datamind.models import CreateTribeCommand, NequiDataMindConfig
from nequi_datamind.plugin.plans.registry import (
    get_plan_definition,
    resolve_required_ref_aliases,
)


def test_get_plan_definition_resolves_registered_command_types() -> None:
    assert get_plan_definition("create_tribe").required_ref_aliases is not None
    assert get_plan_definition("create_dp").build_changeset is not None
    assert get_plan_definition("update_dp").build_changeset is not None


def test_get_plan_definition_raises_for_unsupported_command_type() -> None:
    with pytest.raises(ValueError, match="Unsupported command payload"):
        get_plan_definition("unknown")


def test_resolve_required_ref_aliases_dispatches_to_plan() -> None:
    aliases = resolve_required_ref_aliases(
        NequiDataMindConfig(default_tribe_parent_alias="docs_root"),
        CreateTribeCommand(tribe_name="Core"),
    )

    assert aliases == {"docs_root"}
