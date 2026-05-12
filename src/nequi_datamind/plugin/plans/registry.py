from dataclasses import dataclass
from typing import Any, Callable

from wikiops_sdk.contracts import PluginManifest, PluginResourceProvider
from wikiops_sdk.domain import ChangeSet, ExecutionContext

from nequi_datamind.models import NequiDataMindConfig

from . import create_dp, create_tribe, update_dp


@dataclass(frozen=True)
class PlanDefinition:
    """Container for plan-level callbacks used by command dispatch.

    Attributes:
        required_ref_aliases: Function that returns reference aliases required
            before planning for a given command.
        build_changeset: Function that builds the ``ChangeSet`` for a command.
    """

    required_ref_aliases: Callable[[NequiDataMindConfig, Any], set[str]]
    build_changeset: Callable[..., ChangeSet]


PLAN_REGISTRY = {
    "create_tribe": PlanDefinition(
        required_ref_aliases=create_tribe.required_ref_aliases,
        build_changeset=create_tribe.build_changeset,
    ),
    "create_dp": PlanDefinition(
        required_ref_aliases=create_dp.required_ref_aliases,
        build_changeset=create_dp.build_changeset,
    ),
    "update_dp": PlanDefinition(
        required_ref_aliases=update_dp.required_ref_aliases,
        build_changeset=update_dp.build_changeset,
    ),
}


def get_plan_definition(command_type: str) -> PlanDefinition:
    """Resolve the registered plan definition for a command type.

    Args:
        command_type: Command payload type (for example ``"create_dp"``).

    Returns:
        The ``PlanDefinition`` associated with ``command_type``.

    Raises:
        ValueError: If ``command_type`` is not supported by the registry.

    Examples:
        >>> get_plan_definition("create_dp")  # doctest: +SKIP
        PlanDefinition(...)
    """
    try:
        return PLAN_REGISTRY[command_type]
    except KeyError as exc:
        raise ValueError(f"Unsupported command payload: {command_type}") from exc


def resolve_required_ref_aliases(
    config: NequiDataMindConfig,
    command: Any,
) -> set[str]:
    """Dispatch required-alias resolution to the command-specific plan.

    Args:
        config: Plugin configuration used by the selected plan.
        command: Command payload containing a ``type`` field.

    Returns:
        The set of reference aliases required by the selected command plan.

    Examples:
        >>> resolve_required_ref_aliases(config=None, command=None)  # doctest: +SKIP
        {'some_alias'}
    """
    return get_plan_definition(command.type).required_ref_aliases(config, command)


def build_changeset(
    ctx: ExecutionContext,
    config: NequiDataMindConfig,
    command: Any,
    *,
    resources: PluginResourceProvider,
    manifest: PluginManifest,
) -> ChangeSet:
    """Dispatch changeset construction to the command-specific plan.

    Args:
        ctx: Execution context with resolved references/documents.
        config: Plugin configuration passed through to the selected plan.
        command: Command payload containing a ``type`` field.
        resources: Resource provider used by plans that render templates.
        manifest: Plugin manifest passed to the selected plan.

    Returns:
        The ``ChangeSet`` produced by the selected command plan.

    Examples:
        >>> build_changeset(ctx=None, config=None, command=None, resources=None, manifest=None)  # doctest: +SKIP
        ChangeSet(...)
    """
    return get_plan_definition(command.type).build_changeset(
        ctx,
        config,
        command,
        resources=resources,
        manifest=manifest,
    )
