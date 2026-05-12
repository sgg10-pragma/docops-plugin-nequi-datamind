from typing import Any, Dict

from jinja2 import Environment, StrictUndefined
from wikiops_sdk.contracts import PluginResourceProvider

from nequi_datamind.models import (
    DP_ARCHITECTURE_ASSET_KEY,
    CreateTribeCommand,
    DataProductPageCreate,
    InventoryRow,
)
from nequi_datamind.parser import render_additional_info_block, render_markdown_link


def _serialize_inventory_row(row: InventoryRow) -> Dict[str, str]:
    """Serialize an inventory row into a template-friendly dictionary.

    Args:
        row: Inventory row model to serialize.

    Returns:
        A dictionary with normalized keys expected by tribe page templates.

    Examples:
        >>> _serialize_inventory_row(row=None)  # doctest: +SKIP
        {'name': '...', 'status': '...', 'documentation_cell': '...'}
    """
    return {
        "name": row.name,
        "status": row.status,
        "platform": row.platform,
        "description": row.description,
        "frequency": row.frequency,
        "execution_date": row.execution_date,
        "execution_time": row.execution_time,
        "service_id": row.service_id,
        "documentation_cell": render_markdown_link(row.documentation_link),
    }


def render_template(
    resources: PluginResourceProvider, template_path: str, context: Dict[str, Any]
) -> str:
    """Render a Jinja template from plugin resources using strict variables.

    Args:
        resources: Plugin resource provider used to read template content.
        template_path: Relative path to the template file in plugin resources.
        context: Template variables passed to Jinja rendering.

    Returns:
        Rendered markdown text ending with a single trailing newline.

    Examples:
        >>> render_template(resources=None, template_path="...", context={})  # doctest: +SKIP
        '...\\n'
    """
    template_source = resources.read_text(template_path)
    environment = Environment(undefined=StrictUndefined, autoescape=False)
    template = environment.from_string(template_source)
    return template.render(**context).rstrip() + "\n"


def render_new_tribe_page(
    resources: PluginResourceProvider,
    template_path: str,
    command: CreateTribeCommand,
) -> str:
    """Render a new tribe page from a command payload and template.

    Args:
        resources: Plugin resource provider used to load the template.
        template_path: Relative path to the tribe page template.
        command: Tribe creation command containing page data.

    Returns:
        Rendered tribe page markdown.

    Examples:
        >>> render_new_tribe_page(resources=None, template_path="...", command=None)  # doctest: +SKIP
        '...\\n'
    """
    return render_template(
        resources,
        template_path,
        {
            "tribe_name": command.tribe_name,
            "cell_name": command.cell_name,
            "purpose": command.purpose,
            "inventory_rows": [
                _serialize_inventory_row(row) for row in command.inventory
            ],
        },
    )


def render_dp_architecture_block(
    asset_key: str = DP_ARCHITECTURE_ASSET_KEY,
) -> str:
    """Render the default architecture section for data product pages.

    Args:
        asset_key: Asset key used in the ``asset://`` image reference.

    Returns:
        Markdown block with heading and architecture image reference.

    Examples:
        >>> render_dp_architecture_block("dp-arch")
        '## Arquitectura de referencia\\n![Arquitectura de referencia](asset://dp-arch)'
    """
    return (
        "## Arquitectura de referencia\n"
        f"![Arquitectura de referencia](asset://{asset_key})"
    )


def render_new_dp_page(
    resources: PluginResourceProvider,
    template_path: str,
    page: DataProductPageCreate,
) -> str:
    """Render a new data product page from a model and template.

    Args:
        resources: Plugin resource provider used to load the template.
        template_path: Relative path to the data product page template.
        page: Data product page payload with metadata, outputs, and DAG info.

    Returns:
        Rendered data product page markdown.

    Examples:
        >>> render_new_dp_page(resources=None, template_path="...", page=None)  # doctest: +SKIP
        '...\\n'
    """
    return render_template(
        resources,
        template_path,
        {
            "name": page.name,
            "service_id": page.service_id,
            "github_link": page.github_link,
            "description": page.info.description,
            "frequency": page.info.frequency,
            "execution_date": page.info.execution_date,
            "execution_time": page.info.execution_time,
            "sources": page.info.sources,
            "components": page.info.components,
            "developer": page.info.developer,
            "outputs": [output.model_dump(by_alias=True) for output in page.outputs],
            "dags": [dag.model_dump() for dag in page.dags],
            "additional_info_block": (
                render_additional_info_block(page.additional_info.markdown_content)
                if page.additional_info
                else ""
            ),
            "architecture_block": render_dp_architecture_block(),
        },
    )
