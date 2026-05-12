from pydantic import Field
from wikiops_sdk.domain import AssetDefinition

from .base import StrictModel
from .common import MarkdownLink


class InventoryRow(StrictModel):
    index: int | None = Field(default=None, description="Display index in the table.")
    name: str = Field(..., description="Display name of the Data Product.")
    status: str = Field(..., description="Lifecycle status.")
    platform: str = Field(..., description="Owning or hosting platform.")
    description: str = Field(..., description="Short description for the inventory.")
    frequency: str = Field(..., description="Execution frequency.")
    execution_date: str = Field(
        default="", description="Execution date or schedule expression."
    )
    execution_time: str = Field(default="", description="Execution time in UTC.")
    service_id: str = Field(..., description="Service identifier.")
    documentation_link: MarkdownLink | None = Field(
        default=None, description="Link to the child documentation page."
    )


class DataProductInfo(StrictModel):
    description: str = Field(..., description="Narrative description of the model.")
    frequency: str = Field(..., description="Execution frequency.")
    execution_date: str = Field(default="", description="Execution date or rule.")
    execution_time: str = Field(default="", description="Execution time.")
    sources: list[str] = Field(
        default_factory=list, description="Source systems or tables."
    )
    components: list[str] = Field(
        default_factory=list, description="Model components or pipelines."
    )
    developer: str = Field(default="", description="Owning developer or team.")


class DataProductOutput(StrictModel):
    domain: str = Field(..., description="Output domain.")
    subdomain: str = Field(..., description="Output sub-domain.")
    schema_name: str = Field(
        ...,
        alias="schema",
        serialization_alias="schema",
        description="Target schema.",
    )
    table_name: str = Field(..., description="Target table name.")
    description: str = Field(..., description="Description of the output table.")
    partitioning: str = Field(default="", description="Partitioning strategy.")


class DataProductDagRow(StrictModel):
    name: str = Field(..., description="DAG name.")
    documentation_link: str = Field(..., description="DAG documentation link.")
    lifespan_link: str = Field(..., description="DAG lifespan link.")


class DataProductPageAssets(StrictModel):
    arch_diagram: AssetDefinition | None = Field(
        default=None,
        description="Architecture diagram asset used in the managed architecture section.",
    )


class DataProductAdditionalInfo(StrictModel):
    markdown_content: str = Field(
        ..., description="Additional information in markdown format."
    )
    assets: dict[str, AssetDefinition] = Field(
        default_factory=dict,
        description=(
            "Asset declarations addressable from markdown with explicit "
            "asset://<key> references."
        ),
    )


class DataProductPageCreate(StrictModel):
    name: str = Field(..., description="Display name of the Data Product page.")
    service_id: str = Field(..., description="Service identifier shown in the badge.")
    github_link: str = Field(..., description="Repository URL shown in the page.")
    info: DataProductInfo = Field(..., description="Main managed markdown section.")
    outputs: list[DataProductOutput] = Field(
        default_factory=list, description="Managed outputs table rows."
    )
    dags: list[DataProductDagRow] = Field(
        default_factory=list, description="Managed DAG documentation table rows."
    )
    assets: DataProductPageAssets | None = Field(
        default=None,
        description="Asset declarations used while rendering the initial DP page.",
    )
    additional_info: DataProductAdditionalInfo | None = Field(
        default=None,
        description="Additional information in markdown format.",
    )
