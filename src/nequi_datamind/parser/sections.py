import re
from typing import List

from nequi_datamind.models import (
    InventoryRow,
    DataProductOutput,
    DataProductDagRow,
    MarkdownLink,
    DataProductInfo,
)
from .markdown import (
    parse_markdown_link,
    parse_markdown_table,
    _row_is_empty,
    _to_int,
    _render_table_line,
    render_markdown_link,
    _find_line_index,
    _consume_scalar_detail,
    _consume_list_detail,
)

# Inventory table

INVENTORY_HEADERS = [
    "Indice",
    "Nombre",
    "Estado",
    "Plataforma",
    "Descripcion",
    "Frecuencia",
    "Fecha de Ejecucion",
    "Hora",
    "ServiceID",
    "Link Documentacion",
]
INVENTORY_HEADER_LINE = (
    "| Índice | Nombre | Estado | Plataforma | Descripción | Frecuencia | "
    "Fecha de Ejecución | Hora | ServiceID | Link Documentación |"
)
INVENTORY_SEPARATOR_LINE = "|:---:|:---|:---:|:---:|:---|:---:|:---:|:---:|:---:|:---|"


# Output table

OUTPUT_HEADERS = [
    "Indice",
    "Dominio",
    "Sub-dominio",
    "Esquema",
    "Nombre de tabla",
    "Descripcion sobre el contenido de la tabla",
    "Particionamiento",
]
OUTPUT_HEADER_LINE = (
    "| Índice | Dominio | Sub-dominio | Esquema | Nombre de tabla | "
    "Descripción sobre el contenido de la tabla | Particionamiento |"
)
OUTPUT_SEPARATOR_LINE = "| :---: | :--- | :--- | :--- | :--- | :--- | :--- |"


# Dag table

DAG_HEADERS = [
    "Indice",
    "Nombre del DAG",
    "Documentacion del DAG",
    "Hoja de Vida del DAG",
]
DAG_HEADER_LINE = (
    "| Índice | Nombre del DAG | Documentación del DAG | Hoja de Vida del DAG |"
)
DAG_SEPARATOR_LINE = "| :---: | :--- | :--- | :--- |"


def _inventory_key(value: str) -> str:
    """Build a normalized inventory key from a row name.

    Args:
        value: Inventory row name.

    Returns:
        A lowercase, trimmed key suitable for case-insensitive matching.

    Examples:
        >>> _inventory_key("  Data Product A ")
        'data product a'
    """
    return value.strip().lower()


def parse_inventory_table(table_markdown: str) -> List[InventoryRow]:
    """Parse inventory markdown table content into inventory row models.

    Args:
        table_markdown: Markdown table text for the inventory section.

    Returns:
        A list of ``InventoryRow`` values, excluding rows that are entirely
        blank.

    Examples:
        >>> text = "| Índice | Nombre | Estado |\\n| --- | --- | --- |\\n| 1 | DP A | Activo |"
        >>> parse_inventory_table(text)[0].name
        'DP A'
    """
    parsed_rows = parse_markdown_table(table_markdown)
    rows: List[InventoryRow] = []
    for row in parsed_rows:
        if _row_is_empty(row.values()):
            continue
        rows.append(
            InventoryRow(
                index=_to_int(row.get("Indice", "")),
                name=row.get("Nombre", ""),
                status=row.get("Estado", ""),
                platform=row.get("Plataforma", ""),
                description=row.get("Descripcion", ""),
                frequency=row.get("Frecuencia", ""),
                execution_date=row.get("Fecha de Ejecucion", ""),
                execution_time=row.get("Hora", ""),
                service_id=row.get("ServiceID", ""),
                documentation_link=parse_markdown_link(
                    row.get("Link Documentacion", "")
                ),
            )
        )
    return rows


def render_inventory_table(rows: List[InventoryRow]) -> str:
    """Render inventory rows into a markdown table.

    Rows are sorted by normalized ``name`` before rendering.

    Args:
        rows: Inventory rows to render.

    Returns:
        A markdown table string including header and separator lines.

    Examples:
        >>> render_inventory_table([]).splitlines()[0].startswith("| Índice |")
        True
    """
    ordered_rows = sorted(rows, key=lambda row: row.name.strip().lower())
    lines = [INVENTORY_HEADER_LINE, INVENTORY_SEPARATOR_LINE]
    for index, row in enumerate(ordered_rows, start=1):
        lines.append(
            _render_table_line(
                [
                    str(index),
                    row.name,
                    row.status,
                    row.platform,
                    row.description,
                    row.frequency,
                    row.execution_date,
                    row.execution_time,
                    row.service_id,
                    render_markdown_link(row.documentation_link),
                ]
            )
        )
    if len(lines) == 2:
        lines.append(_render_table_line([""] * len(INVENTORY_HEADERS)))
    return "\n".join(lines)


def upsert_inventory_row(
    rows: List[InventoryRow], row: InventoryRow
) -> tuple[List[InventoryRow], int]:
    """Insert or replace an inventory row by normalized name.

    If multiple existing rows share the same normalized name, all are removed
    and only one replacement row is kept.

    Args:
        rows: Current inventory rows.
        row: Row to insert or use as replacement.

    Returns:
        A tuple ``(updated_rows, replaced_count)`` where ``replaced_count`` is
        the number of rows removed due to key matches.

    Examples:
        >>> # Replaces rows matching the same normalized name.
        >>> upsert_inventory_row(rows=[], row=None)  # doctest: +SKIP
        ([], 0)
    """
    output: List[InventoryRow] = []
    replaced = 0
    key = _inventory_key(row.name)
    for current in rows:
        if _inventory_key(current.name) == key:
            if replaced == 0:
                output.append(row)
            replaced += 1
            continue
        output.append(current)
    if replaced == 0:
        output.append(row)
    return output, replaced


def parse_outputs_table(table_markdown: str) -> List[DataProductOutput]:
    """Parse outputs markdown table content into output row models.

    Args:
        table_markdown: Markdown table text for data product outputs.

    Returns:
        A list of ``DataProductOutput`` values, excluding rows that are entirely
        blank.

    Examples:
        >>> text = "| Índice | Dominio | Esquema | Nombre de tabla |\\n| --- | --- | --- | --- |\\n| 1 | dom | sch | tbl |"
        >>> parse_outputs_table(text)[0].table_name
        'tbl'
    """
    parsed_rows = parse_markdown_table(table_markdown)
    rows: List[DataProductOutput] = []
    for row in parsed_rows:
        if _row_is_empty(row.values()):
            continue
        rows.append(
            DataProductOutput(
                domain=row.get("Dominio", ""),
                subdomain=row.get("Sub-dominio", ""),
                schema_name=row.get("Esquema", ""),
                table_name=row.get("Nombre de tabla", ""),
                description=row.get("Descripcion sobre el contenido de la tabla", ""),
                partitioning=row.get("Particionamiento", ""),
            )
        )
    return rows


def render_outputs_table(rows: list[DataProductOutput]) -> str:
    """Render output rows into a markdown table.

    Args:
        rows: Output rows to render.

    Returns:
        A markdown table string including header and separator lines.

    Examples:
        >>> render_outputs_table([]).splitlines()[0].startswith("| Índice |")
        True
    """
    lines = [OUTPUT_HEADER_LINE, OUTPUT_SEPARATOR_LINE]
    for index, row in enumerate(rows, start=1):
        lines.append(
            _render_table_line(
                [
                    str(index),
                    row.domain,
                    row.subdomain,
                    row.schema_name,
                    row.table_name,
                    row.description,
                    row.partitioning,
                ]
            )
        )
    return "\n".join(lines)


def parse_dags_table(table_markdown: str) -> List[DataProductDagRow]:
    """Parse DAG markdown table content into DAG row models.

    For markdown links in documentation/lifespan columns, the link target is
    extracted and stored.

    Args:
        table_markdown: Markdown table text for DAG documentation.

    Returns:
        A list of ``DataProductDagRow`` values, excluding rows that are entirely
        blank.

    Examples:
        >>> text = "| Índice | Nombre del DAG |\\n| --- | --- |\\n| 1 | dag_a |"
        >>> parse_dags_table(text)[0].name
        'dag_a'
    """
    parsed_rows = parse_markdown_table(table_markdown)
    rows: List[DataProductDagRow] = []
    for row in parsed_rows:
        if _row_is_empty(row.values()):
            continue
        rows.append(
            DataProductDagRow(
                name=row.get("Nombre del DAG", ""),
                documentation_link=(
                    parse_markdown_link(row.get("Documentacion del DAG", "")).target
                    if parse_markdown_link(row.get("Documentacion del DAG", ""))
                    else ""
                ),
                lifespan_link=(
                    parse_markdown_link(row.get("Hoja de Vida del DAG", "")).target
                    if parse_markdown_link(row.get("Hoja de Vida del DAG", ""))
                    else ""
                ),
            )
        )
    return rows


def render_dags_table(rows: List[DataProductDagRow]) -> str:
    """Render DAG rows into a markdown table.

    Args:
        rows: DAG rows to render.

    Returns:
        A markdown table string including header and separator lines. Link fields
        are rendered as labeled markdown links.

    Examples:
        >>> render_dags_table([]).splitlines()[0].startswith("| Índice |")
        True
    """
    lines = [DAG_HEADER_LINE, DAG_SEPARATOR_LINE]
    for index, row in enumerate(rows, start=1):
        lines.append(
            _render_table_line(
                [
                    str(index),
                    row.name,
                    render_markdown_link(
                        MarkdownLink(
                            label="Documentación", target=row.documentation_link
                        )
                    ),
                    render_markdown_link(
                        MarkdownLink(label="Hoja de Vida", target=row.lifespan_link)
                    ),
                ]
            )
        )
    return "\n".join(lines)


def parse_dp_info_block(block_markdown: str) -> DataProductInfo:
    """Parse the dp-info managed block into a structured info model.

    The parser expects a description section followed by a details section with
    specific scalar and list fields.

    Args:
        block_markdown: Raw markdown content from the ``dp-info`` block.

    Returns:
        A populated ``DataProductInfo`` instance.

    Raises:
        ValueError: If required headings are missing or a required detail entry
            cannot be parsed.

    Examples:
        >>> parse_dp_info_block("## Descripción\\nText\\n## Detalles")  # doctest: +SKIP
        DataProductInfo(...)
    """
    lines = block_markdown.splitlines()
    description_index = _find_line_index(lines, "Descripcion")
    details_index = _find_line_index(lines, "Detalles")
    if description_index is None or details_index is None:
        raise ValueError("The dp-info block does not contain the expected headings.")

    description = "\n".join(lines[description_index + 1 : details_index]).strip()
    cursor = details_index + 1

    frequency, cursor = _consume_scalar_detail(lines, cursor, "Frecuencia")
    execution_date, cursor = _consume_scalar_detail(lines, cursor, "Fecha de ejecucion")
    execution_time, cursor = _consume_scalar_detail(lines, cursor, "Hora")
    sources, cursor = _consume_list_detail(lines, cursor, "Fuentes")
    components, cursor = _consume_list_detail(lines, cursor, "Componentes del modelo")
    developer, _ = _consume_scalar_detail(lines, cursor, "Desarrollador")

    return DataProductInfo(
        description=description,
        frequency=frequency,
        execution_date=execution_date,
        execution_time=execution_time,
        sources=sources,
        components=components,
        developer=developer,
    )


def render_dp_info_block(info: DataProductInfo) -> str:
    """Render a ``DataProductInfo`` model as markdown block content.

    Args:
        info: Data product info model to render.

    Returns:
        Markdown content containing description and details sections.

    Examples:
        >>> render_dp_info_block(info=None).startswith("## 📋 Descripción")  # doctest: +SKIP
        True
    """
    lines = [
        "## 📋 Descripción",
        info.description,
        "",
        "## 📊 Detalles",
        f"- **Frecuencia:** {info.frequency}",
        f"- **Fecha de ejecución:** {info.execution_date}",
        f"- **Hora:** {info.execution_time}",
        "- **Fuentes:**",
    ]
    lines.extend(f"  - {source}" for source in info.sources)
    lines.append("- **Componentes del modelo:**")
    lines.extend(f"  - {component}" for component in info.components)
    lines.append(f"- **Desarrollador:** {info.developer}")
    return "\n".join(lines).rstrip()


def parse_additional_info_block(block_markdown: str) -> str:
    """Normalize additional-info block content for storage.

    Args:
        block_markdown: Raw additional-info markdown content.

    Returns:
        The trimmed markdown content.

    Examples:
        >>> parse_additional_info_block("\\n Notes \\n")
        'Notes'
    """
    return block_markdown.strip()


def render_additional_info_block(markdown_content: str) -> str:
    """Normalize additional-info markdown before rendering.

    Args:
        markdown_content: Additional-info content to render.

    Returns:
        The trimmed markdown content.

    Examples:
        >>> render_additional_info_block("\\n Notes \\n")
        'Notes'
    """
    return markdown_content.strip()
