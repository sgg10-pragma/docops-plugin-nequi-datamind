from dataclasses import dataclass
import re
from typing import AbstractSet, Any, Mapping

from docops_sdk.domain import PutAssetOperation, WarningMessage

from data_products.models import (
    CreateDpCommand,
    DP_ARCHITECTURE_ASSET_KEY,
    DataProductsConfig,
    UpdateDpCommand,
)


ASSET_KEY_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
_FENCED_CODE_BLOCK_RE = re.compile(
    r"(^|\n)(```|~~~)[^\n]*\n.*?\n\2[ \t]*(?=\n|$)",
    re.DOTALL,
)
_INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
_MARKDOWN_IMAGE_ASSET_RE = re.compile(
    r"!\[[^\]]*\]\(\s*<?asset://(?P<key>[^)\s>]+)>?"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)",
)
_HTML_IMAGE_ASSET_RE = re.compile(
    r"<img\b[^>]*\bsrc\s*=\s*(?:"
    r'"asset://(?P<double>[^"\s>]+)"|'
    r"'asset://(?P<single>[^'\s>]+)'|"
    r"asset://(?P<bare>[^\s>]+)"
    r")[^>]*>",
    re.IGNORECASE,
)


@dataclass
class AdditionalInfoAssetPlan:
    operations: list[PutAssetOperation]
    warnings: list[WarningMessage]
    blocking_warnings: list[WarningMessage]
    referenced_keys: set[str]


def resolve_create_dp_architecture_asset(
    config: DataProductsConfig,
    command: CreateDpCommand,
):
    """Resolve the architecture asset used when creating a data product page.

    Resolution priority is command-provided asset first, then configured default
    asset. If the default asset exists and is marked as non-overridable, command
    input cannot replace it.

    Args:
        config: Plugin configuration containing default data product assets.
        command: Create command that may include page-level architecture assets.

    Returns:
        The selected architecture asset definition, or ``None`` when neither a
        command asset nor a configured default is available.

    Raises:
        ValueError: If the command provides an architecture asset while the
            configured default exists and is marked as non-overridable.

    Examples:
        >>> resolve_create_dp_architecture_asset(config=None, command=None)  # doctest: +SKIP
        object()
    """
    configured_asset = config.default_dp_assets.arch_diagram
    input_asset = command.page.assets.arch_diagram if command.page.assets else None
    if input_asset is not None:
        if configured_asset is not None and not configured_asset.overridable:
            raise ValueError(
                "The default architecture diagram asset is marked as non-overridable and cannot be replaced from command.page.assets.arch_diagram."
            )
        return input_asset
    return configured_asset


def resolve_update_dp_architecture_asset(command: UpdateDpCommand):
    """Resolve the optional architecture asset included in an update command.

    Args:
        command: Update command that may include patch-level assets.

    Returns:
        The architecture asset definition from the patch when present;
        otherwise ``None``.

    Examples:
        >>> resolve_update_dp_architecture_asset(command=None)  # doctest: +SKIP
        object()
    """
    return command.patch.assets.arch_diagram if command.patch.assets else None


def extract_asset_image_keys(markdown_content: str) -> set[str]:
    """Extract valid ``asset://`` keys referenced from markdown or HTML images.

    Code blocks and inline code are ignored to avoid false positives from
    examples or snippets embedded in free-form markdown.
    """
    raw_keys = _extract_raw_asset_image_keys(markdown_content)
    return {key for key in raw_keys if ASSET_KEY_RE.fullmatch(key)}


def plan_additional_info_asset_operations(
    markdown_content: str,
    declared_assets: Mapping[str, Any] | None,
    *,
    available_asset_keys: AbstractSet[str] = frozenset(),
    parent_document_ref: Any = None,
    reason: str,
) -> AdditionalInfoAssetPlan:
    """Plan uploads for assets explicitly referenced from additional-info.

    Only assets declared and referenced from markdown image syntax or HTML
    ``<img>`` tags are uploaded. Unused declarations emit warnings and are
    skipped. Invalid or unresolved references are returned as blocking warnings.
    """
    declared_assets = dict(declared_assets or {})
    declared_keys = set(declared_assets)
    raw_referenced_keys = _extract_raw_asset_image_keys(markdown_content)
    referenced_keys = {
        key for key in raw_referenced_keys if ASSET_KEY_RE.fullmatch(key)
    }

    invalid_reference_keys = sorted(
        {key for key in raw_referenced_keys if not ASSET_KEY_RE.fullmatch(key)}
    )
    invalid_declared_keys = sorted(
        key for key in declared_keys if not ASSET_KEY_RE.fullmatch(key)
    )
    reserved_declared_keys = sorted(
        key for key in declared_keys if key == DP_ARCHITECTURE_ASSET_KEY
    )
    missing_keys = sorted(
        referenced_keys.difference(available_asset_keys).difference(declared_keys)
    )
    unused_keys = sorted(declared_keys.difference(referenced_keys))

    warnings: list[WarningMessage] = []
    if unused_keys:
        warnings.append(
            WarningMessage(
                code="additional_info_assets_not_referenced",
                message=(
                    "Some additional-info assets will not be uploaded because they are not "
                    "referenced from markdown."
                ),
                details={"keys": unused_keys},
            )
        )

    blocking_warnings: list[WarningMessage] = []
    if invalid_reference_keys:
        blocking_warnings.append(
            WarningMessage(
                code="additional_info_asset_refs_invalid",
                message=(
                    "Some additional-info image references use invalid asset keys. Asset keys "
                    "must match the pattern [a-z0-9][a-z0-9._-]*."
                ),
                details={"keys": invalid_reference_keys},
            )
        )
    if invalid_declared_keys:
        blocking_warnings.append(
            WarningMessage(
                code="additional_info_asset_keys_invalid",
                message=(
                    "Some declared additional-info asset keys are invalid. Asset keys must "
                    "match the pattern [a-z0-9][a-z0-9._-]*."
                ),
                details={"keys": invalid_declared_keys},
            )
        )
    if reserved_declared_keys:
        blocking_warnings.append(
            WarningMessage(
                code="additional_info_asset_keys_reserved",
                message=(
                    "Some declared additional-info asset keys are reserved and must be "
                    "managed through structured page assets instead."
                ),
                details={"keys": reserved_declared_keys},
            )
        )
    if missing_keys:
        blocking_warnings.append(
            WarningMessage(
                code="additional_info_asset_refs_missing",
                message=(
                    "Some asset:// references in additional info are not declared and are not "
                    "already available on the target page."
                ),
                details={"keys": missing_keys},
            )
        )

    if blocking_warnings:
        return AdditionalInfoAssetPlan(
            operations=[],
            warnings=warnings,
            blocking_warnings=blocking_warnings,
            referenced_keys=referenced_keys,
        )

    operations = [
        plan_asset_operation(
            asset_key=key,
            asset_definition=declared_assets[key],
            parent_document_ref=parent_document_ref,
            reason=f"{reason} ({key}).",
        )
        for key in sorted(referenced_keys.intersection(declared_keys))
    ]
    return AdditionalInfoAssetPlan(
        operations=operations,
        warnings=warnings,
        blocking_warnings=[],
        referenced_keys=referenced_keys,
    )


def plan_asset_operation(
    *,
    asset_key: str,
    asset_definition: Any,
    reason: str,
    parent_document_ref: Any = None,
) -> PutAssetOperation:
    """Build a ``PutAssetOperation`` from an asset definition.

    Args:
        asset_key: Unique key used to register the asset in the provider.
        asset_definition: Source asset definition object with source/name/media
            metadata fields.
        reason: Human-readable reason associated with the operation.
        parent_document_ref: Optional document reference used to scope the asset.

    Returns:
        A fully populated ``PutAssetOperation`` instance.

    Examples:
        >>> plan_asset_operation(asset_key="arch", asset_definition=None, reason="attach")  # doctest: +SKIP
        PutAssetOperation(...)
    """
    return PutAssetOperation(
        asset_key=asset_key,
        source=asset_definition.source,
        parent_document_ref=parent_document_ref,
        name=asset_definition.name,
        media_type=asset_definition.media_type,
        metadata=asset_definition.metadata,
        reason=reason,
    )


def _extract_raw_asset_image_keys(markdown_content: str) -> list[str]:
    masked_content = _mask_markdown_code(markdown_content)
    keys = [
        match.group("key")
        for match in _MARKDOWN_IMAGE_ASSET_RE.finditer(masked_content)
    ]
    for match in _HTML_IMAGE_ASSET_RE.finditer(masked_content):
        keys.append(
            match.group("double") or match.group("single") or match.group("bare")
        )
    return keys


def _mask_markdown_code(markdown_content: str) -> str:
    masked = _FENCED_CODE_BLOCK_RE.sub(_mask_match, markdown_content)
    return _INLINE_CODE_RE.sub(_mask_match, masked)


def _mask_match(match: re.Match[str]) -> str:
    return " " * len(match.group(0))
