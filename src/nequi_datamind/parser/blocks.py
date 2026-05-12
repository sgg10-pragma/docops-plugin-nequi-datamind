import re
from typing import Dict

from nequi_datamind.models import ManagedBlock


MANAGED_BLOCK_RE = r"(?P<start><!--\s*managed:{name}:start(?P<attrs>[^>]*)-->)(?P<body>.*?)(?P<end><!--\s*managed:{name}:end\s*-->)"


def parse_managed_block_attributes(raw_attributes: str) -> Dict[str, str]:
    """Parse key-value attributes from a managed block start marker.

    Args:
        raw_attributes: Raw attribute segment captured from the managed block
            start marker (for example, ``" format=markdown version=v1"``).

    Returns:
        A dictionary mapping attribute names to their string values.

    Examples:
        >>> parse_managed_block_attributes(" format=markdown source=generator")
        {'format': 'markdown', 'source': 'generator'}
    """
    attributes: Dict[str, str] = {}
    for key, value in re.findall(r"([a-zA-Z0-9_-]+)=([^\s]+)", raw_attributes or ""):
        attributes[key] = value.strip()
    return attributes


def extract_managed_block(content: str, block_name: str) -> ManagedBlock | None:
    """Extract a managed block and its metadata from markdown content.

    Args:
        content: Full markdown text where the managed block is searched.
        block_name: Logical block identifier used in the marker, such as
            ``"summary"`` for ``<!-- managed:summary:start -->``.

    Returns:
        A ``ManagedBlock`` instance when the block is found, otherwise ``None``.

    Examples:
        >>> text = "<!-- managed:summary:start -->\\nOld\\n<!-- managed:summary:end -->"
        >>> block = extract_managed_block(text, "summary")
        >>> block is not None
        True
        >>> block.body
        'Old'
    """
    pattern = re.compile(MANAGED_BLOCK_RE.format(name=re.escape(block_name)), re.DOTALL)
    match = pattern.search(content)
    if not match:
        return None

    attributes = parse_managed_block_attributes(match.group("attrs"))
    return ManagedBlock(
        name=block_name,
        body=match.group("body").strip(),
        start_marker=match.group("start"),
        end_marker=match.group("end"),
        attributes=attributes,
        span_start=match.start(),
        span_end=match.end(),
    )


def replace_managed_block(content: str, block: ManagedBlock, new_body: str) -> str:
    """Replace the body of an existing managed block in the original content.

    Args:
        content: Original markdown text containing the managed block.
        block: Previously extracted managed block with valid source span indexes.
        new_body: New text that will replace the block body.

    Returns:
        Updated markdown content with the managed block body replaced.

    Examples:
        >>> text = "<!-- managed:summary:start -->\\nOld\\n<!-- managed:summary:end -->"
        >>> block = extract_managed_block(text, "summary")
        >>> replace_managed_block(text, block, "New")
        '<!-- managed:summary:start -->\\nNew\\n<!-- managed:summary:end -->'
    """
    rendered_block = (
        f"{block.start_marker}\n" f"{new_body.rstrip()}\n" f"{block.end_marker}"
    )
    return f"{content[:block.span_start]}{rendered_block}{content[block.span_end:]}"


def replace_or_append_managed_block(
    content: str,
    block_name: str,
    block_body: str,
    *,
    block_format: str | None = None,
    append_if_missing: bool = True,
) -> str:
    """Replace a managed block when it exists or append a new block when missing.

    Args:
        content: Original markdown text to update.
        block_name: Logical managed block name used in block markers.
        block_body: New body content for the managed block.
        block_format: Optional value written as ``format=<value>`` in the start marker
            when a new block is appended.
        append_if_missing: If ``True``, append a managed block when it is missing.
            If ``False``, raise a ``ValueError`` when the block does not exist.

    Returns:
        Updated markdown content with the managed block replaced or appended.

    Raises:
        ValueError: If the block is missing and ``append_if_missing`` is ``False``.

    Examples:
        >>> text = "# Title"
        >>> replace_or_append_managed_block(text, "summary", "Generated")
        '# Title\\n\\n<!-- managed:summary:start -->\\nGenerated\\n<!-- managed:summary:end -->\\n'
    """
    existing = extract_managed_block(content, block_name)
    if existing is not None:
        return replace_managed_block(content, existing, block_body)
    if not append_if_missing:
        raise ValueError(f"Managed block '{block_name}' was not found.")

    format_suffix = f" format={block_format}" if block_format else ""
    rendered_block = (
        f"<!-- managed:{block_name}:start{format_suffix} -->\n"
        f"{block_body.rstrip()}\n"
        f"<!-- managed:{block_name}:end -->"
    )
    separator = "\n\n" if content.rstrip() else ""
    return f"{content.rstrip()}{separator}{rendered_block}\n"
