import re
from typing import Iterable

from nequi_datamind.models import MarkdownLink


def _split_table_line(line: str) -> list[str]:
    """Split a markdown table row into trimmed cell values.

    Args:
        line: Raw markdown table line, optionally bounded by ``|``.

    Returns:
        A list of trimmed cell values in the same order they appear.

    Examples:
        >>> _split_table_line("| Name | Owner |")
        ['Name', 'Owner']
    """
    stripped = line.strip().strip("|")
    return [cell.strip() for cell in stripped.split("|")]


def _pad(values: list[str], size: int) -> Iterable[str]:
    """Yield values padded with empty strings up to a fixed size.

    Args:
        values: Source list of values.
        size: Target number of yielded items.

    Returns:
        An iterable yielding ``size`` elements, using empty strings when
        ``values`` has fewer entries than requested.

    Examples:
        >>> list(_pad(["a", "b"], 4))
        ['a', 'b', '', '']
    """
    for index in range(size):
        yield values[index] if index < len(values) else ""


def _render_table_line(cells: list[str]) -> str:
    """Render a list of cells into a markdown table row.

    Args:
        cells: Cell values in row order.

    Returns:
        A markdown-formatted table line.

    Examples:
        >>> _render_table_line(["Name", "Owner"])
        '| Name | Owner |'
    """
    return "| " + " | ".join(cells) + " |"


def _normalize_header(value: str) -> str:
    """Normalize accented vowels in table headers to plain ASCII vowels.

    Args:
        value: Header text that may contain accented Spanish vowels.

    Returns:
        Header text with accented vowels replaced by unaccented equivalents.

    Examples:
        >>> _normalize_header("Descripción")
        'Descripcion'
    """
    return value.translate(
        str.maketrans(
            {
                "á": "a",
                "é": "e",
                "í": "i",
                "ó": "o",
                "ú": "u",
                "Á": "A",
                "É": "E",
                "Í": "I",
                "Ó": "O",
                "Ú": "U",
            }
        )
    )


def _row_is_empty(values: Iterable[str]) -> bool:
    """Check whether all row values are blank after trimming.

    Args:
        values: Iterable of string values representing a parsed row.

    Returns:
        ``True`` when every value is empty or whitespace-only; otherwise ``False``.

    Examples:
        >>> _row_is_empty([" ", "", "\t"])
        True
        >>> _row_is_empty(["value", ""])
        False
    """
    return all(not value.strip() for value in values)


def _to_int(value: str) -> int | None:
    """Convert a numeric string to ``int`` when possible.

    Args:
        value: Input string to parse.

    Returns:
        The parsed integer when the trimmed value contains only digits;
        otherwise ``None``.

    Examples:
        >>> _to_int(" 42 ")
        42
        >>> _to_int("4.2") is None
        True
    """
    stripped = value.strip()
    return int(stripped) if stripped.isdigit() else None


def _find_line_index(lines: list[str], text: str) -> int | None:
    """Find the first line index containing a target text fragment.

    Matching is case-insensitive and normalizes accented vowels on source lines.

    Args:
        lines: Source lines to search.
        text: Text fragment to locate.

    Returns:
        The zero-based index of the first matching line, or ``None`` when there
        is no match.

    Examples:
        >>> _find_line_index(["- **Descripción:** A", "- **Owner:** B"], "descripcion")
        0
    """
    target = text.lower()
    for index, line in enumerate(lines):
        if target in _normalize_header(line).lower():
            return index
    return None


def _skip_blank_lines(lines: list[str], index: int) -> int:
    """Advance an index past blank lines.

    Args:
        lines: Source lines.
        index: Initial zero-based index.

    Returns:
        The first index at or after ``index`` pointing to a non-blank line, or
        ``len(lines)`` when no non-blank lines remain.

    Examples:
        >>> _skip_blank_lines(["", "  ", "value"], 0)
        2
    """
    while index < len(lines) and not lines[index].strip():
        index += 1
    return index


def _consume_scalar_detail(lines: list[str], index: int, label: str) -> tuple[str, int]:
    """Parse a scalar detail line formatted as a markdown bullet.

    Expected format: ``- **<label>:** <value>`` (accent-insensitive for label).

    Args:
        lines: Source lines to parse.
        index: Starting index where the detail is expected.
        label: Detail label to match.

    Returns:
        A tuple ``(value, next_index)`` where ``value`` is the extracted scalar
        text and ``next_index`` points to the following line.

    Raises:
        ValueError: If no valid scalar detail line is found for ``label``.

    Examples:
        >>> lines = ["", "- **Owner:** Data Platform"]
        >>> _consume_scalar_detail(lines, 0, "Owner")
        ('Data Platform', 2)
    """
    index = _skip_blank_lines(lines, index)
    if index >= len(lines):
        raise ValueError(f"Expected detail line for '{label}'.")
    normalized_label = _normalize_header(label)
    pattern = re.compile(
        rf"^-\s+\*\*{re.escape(normalized_label)}:\*\*\s*(.*)$",
        re.IGNORECASE,
    )
    candidate = _normalize_header(lines[index].strip())
    match = pattern.match(candidate)
    if not match:
        raise ValueError(f"Expected detail line for '{label}'.")
    return match.group(1).strip(), index + 1


def _consume_list_detail(
    lines: list[str], index: int, label: str
) -> tuple[list[str], int]:
    """Parse a list detail section under a markdown bullet header.

    Expected header format: ``- **<label>:**`` followed by list items that start
    with ``-`` until the next section header or end of input.

    Args:
        lines: Source lines to parse.
        index: Starting index where the list header is expected.
        label: List section label to match.

    Returns:
        A tuple ``(items, next_index)`` where ``items`` contains parsed list
        values and ``next_index`` points to the next unconsumed line.

    Raises:
        ValueError: If the list header is missing or a list item has invalid
            formatting.

    Examples:
        >>> lines = ["- **Dependencias:**", "- airflow", "- spark", "- **Owner:** X"]
        >>> _consume_list_detail(lines, 0, "Dependencias")
        (['airflow', 'spark'], 3)
    """
    index = _skip_blank_lines(lines, index)
    if index >= len(lines):
        raise ValueError(f"Expected list header for '{label}'.")
    normalized_label = _normalize_header(label)
    expected = f"- **{normalized_label}:**".lower()
    candidate = _normalize_header(lines[index].strip()).lower()
    if candidate != expected:
        raise ValueError(f"Expected list header for '{label}'.")

    items: list[str] = []
    index += 1
    while index < len(lines):
        stripped = lines[index].strip()
        normalized = _normalize_header(stripped).lower()
        if not stripped:
            index += 1
            continue
        if normalized.startswith("- **"):
            break
        if not stripped.startswith("-"):
            raise ValueError(f"Unexpected list item format for '{label}'.")
        items.append(stripped.lstrip("-").strip())
        index += 1
    return items, index


def parse_markdown_link(value: str) -> MarkdownLink | None:
    """Parse a string into a markdown link model.

    Args:
        value: Raw text that may be in markdown link format ``[label](target)``.

    Returns:
        A ``MarkdownLink`` instance for valid or plain-text inputs, or ``None``
        when the input is empty after trimming.

    Examples:
        >>> parse_markdown_link("[WikiOps](https://example.com)")
        MarkdownLink(label='WikiOps', target='https://example.com')
        >>> parse_markdown_link("Just text")
        MarkdownLink(label='Just text', target='Just text')
    """
    stripped = value.strip()

    if not stripped:
        return None

    match = re.fullmatch(r"\[(?P<label>.+?)\]\((?P<target>.+?)\)", stripped)

    if not match:
        return MarkdownLink(label=stripped, target=stripped)

    return MarkdownLink(label=match.group("label"), target=match.group("target"))


def render_markdown_link(link: MarkdownLink | None) -> str:
    """Render a markdown link model to string format.

    Args:
        link: Link model to render, or ``None``.

    Returns:
        A markdown string in ``[label](target)`` format, or an empty string when
        ``link`` is ``None``.

    Examples:
        >>> render_markdown_link(MarkdownLink(label="Docs", target="/docs"))
        '[Docs](/docs)'
        >>> render_markdown_link(None)
        ''
    """
    if link is None:
        return ""
    return f"[{link.label}]({link.target})"


def parse_markdown_table(table_markdown: str) -> list[dict[str, str]]:
    """Parse a markdown table into a list of row dictionaries.

    Args:
        table_markdown: Full markdown content containing a table. Non-table lines
            are ignored.

    Returns:
        A list of dictionaries where keys are normalized headers and values are
        row cell contents. Returns an empty list when the content does not contain
        at least a header row and a separator row.

    Examples:
        >>> text = "| Name | Owner |\\n| --- | --- |\\n| DP1 | Team A |"
        >>> parse_markdown_table(text)
        [{'Name': 'DP1', 'Owner': 'Team A'}]
    """
    lines = [line.strip() for line in table_markdown.splitlines() if line.strip()]
    table_lines = [line for line in lines if line.startswith("|")]
    if len(table_lines) < 2:
        return []

    headers = [_normalize_header(cell) for cell in _split_table_line(table_lines[0])]
    rows: list[dict[str, str]] = []
    for line in table_lines[2:]:
        cells = list(_pad(_split_table_line(line), len(headers)))
        rows.append(dict(zip(headers, cells, strict=True)))
    return rows
