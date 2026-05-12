import re

from nequi_datamind.models import TribePageDocument, DataProductPageDocument

from .markdown import _normalize_header
from .sections import (
    parse_additional_info_block,
    parse_dags_table,
    parse_dp_info_block,
    parse_inventory_table,
    parse_outputs_table,
)
from .blocks import extract_managed_block


def _extract_heading_suffix(content: str, prefix: str) -> str | None:
    """Extract the suffix text from the first heading that matches a prefix.

    Args:
        content: Full markdown content to inspect.
        prefix: Heading prefix to match (for example, ``"Tribu"``).

    Returns:
        The extracted suffix text when a matching heading is found; otherwise
        ``None``.

    Examples:
        >>> _extract_heading_suffix("# Tribu Pagos", "Tribu")
        'Pagos'
    """
    for line in content.splitlines():
        if not line.startswith("#"):
            continue
        normalized = _normalize_header(line)
        match = re.search(rf"{re.escape(prefix)}\s+(.+)$", normalized, re.IGNORECASE)
        if match:
            return line[-len(match.group(1)) :].strip()
    return None


def _extract_inline_field(content: str, label: str) -> str | None:
    """Extract the value of a markdown inline field.

    The expected line format is ``**<label>:** <value>``.

    Args:
        content: Full markdown content.
        label: Field label to search for.

    Returns:
        The extracted field value when found; otherwise ``None``.

    Examples:
        >>> _extract_inline_field("**Celula:** Plataforma", "Celula")
        'Plataforma'
    """
    normalized_label = _normalize_header(label).lower()
    for line in content.splitlines():
        normalized = _normalize_header(line).lower()
        if not normalized.startswith(f"**{normalized_label}:**"):
            continue
        _, _, value = line.partition(":**")
        return value.strip()
    return None


def _extract_href(content: str) -> str | None:
    """Extract the first hyperlink target from an HTML anchor tag.

    Args:
        content: Text that may contain an ``<a href="...">`` element.

    Returns:
        The URL from the first ``href`` attribute, or ``None`` when absent.

    Examples:
        >>> _extract_href('<a href="https://github.com/org/repo">Repo</a>')
        'https://github.com/org/repo'
    """
    match = re.search(r'<a href="([^"]+)"', content)
    return match.group(1).strip() if match else None


def _extract_service_id(content: str) -> str | None:
    """Extract the service identifier from a Service ID URL fragment.

    Args:
        content: Text containing a ``Service%20ID-...`` pattern.

    Returns:
        The extracted service ID value, or ``None`` when no match is found.

    Examples:
        >>> _extract_service_id("...Service%20ID-dp-nequi-core)")
        'dp-nequi-core'
    """
    match = re.search(r"Service%20ID-([^-)]+)", content)
    return match.group(1).strip() if match else None


def _extract_html_bold_value(content: str) -> str | None:
    """Extract the first value enclosed in HTML bold tags.

    Args:
        content: Text that may contain ``<b>...</b>`` tags.

    Returns:
        The first bold-tag value stripped of surrounding whitespace, or
        ``None`` when no bold segment exists.

    Examples:
        >>> _extract_html_bold_value("Name: <b>DP Payments</b>")
        'DP Payments'
    """
    match = re.search(r"<b>(.*?)</b>", content, re.DOTALL)
    return match.group(1).strip() if match else None


def parse_tribe_page(
    content: str, inventory_block_name: str = "inventory"
) -> TribePageDocument:
    """Parse tribe page markdown into a structured tribe document model.

    Args:
        content: Raw tribe page markdown.
        inventory_block_name: Managed block name containing the inventory table.

    Returns:
        A ``TribePageDocument`` populated with heading fields, optional inventory,
        managed blocks map, and original raw content.

    Examples:
        >>> page = parse_tribe_page("# Tribu Pagos\n**Celula:** Plataforma")
        >>> page.tribe_name
        'Pagos'
    """
    block = extract_managed_block(content, inventory_block_name)
    inventory = parse_inventory_table(block.body) if block else []
    return TribePageDocument(
        tribe_name=_extract_heading_suffix(content, "Tribu"),
        cell_name=_extract_inline_field(content, "Celula"),
        purpose=_extract_inline_field(content, "Proposito"),
        inventory=inventory,
        blocks={inventory_block_name: block} if block else {},
        raw_content=content,
    )


def parse_dp_page(
    content: str,
    *,
    info_block_name: str = "dp-info",
    outputs_block_name: str = "dp-outputs",
    dags_block_name: str = "dp-dags-docs",
    additional_info_block_name: str = "dp-additional-info",
) -> DataProductPageDocument:
    """Parse data product page markdown into a structured document model.

    Args:
        content: Raw data product page markdown.
        info_block_name: Managed block name containing DP information details.
        outputs_block_name: Managed block name containing outputs table data.
        dags_block_name: Managed block name containing DAG documentation table.
        additional_info_block_name: Managed block name containing additional
            free-form markdown information.

    Returns:
        A ``DataProductPageDocument`` with extracted metadata, parsed sections,
        discovered managed blocks, and original raw content.

    Examples:
        >>> page = parse_dp_page("Name: <b>DP Payments</b>")
        >>> page.name
        'DP Payments'
    """
    info_block = extract_managed_block(content, info_block_name)
    outputs_block = extract_managed_block(content, outputs_block_name)
    dags_block = extract_managed_block(content, dags_block_name)
    additional_info_block = extract_managed_block(content, additional_info_block_name)
    blocks = {
        block.name: block
        for block in [info_block, outputs_block, dags_block, additional_info_block]
        if block is not None
    }

    return DataProductPageDocument(
        name=_extract_html_bold_value(content),
        service_id=_extract_service_id(content),
        github_link=_extract_href(content),
        info=parse_dp_info_block(info_block.body) if info_block else None,
        additional_info=(
            parse_additional_info_block(additional_info_block.body)
            if additional_info_block
            else None
        ),
        outputs=parse_outputs_table(outputs_block.body) if outputs_block else [],
        dags=parse_dags_table(dags_block.body) if dags_block else [],
        blocks=blocks,
        raw_content=content,
    )
