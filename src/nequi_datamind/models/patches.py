from pydantic import Field
from wikiops_sdk.domain import AssetDefinition

from .base import StrictModel
from .content import DataProductOutput, DataProductDagRow, DataProductPageAssets


class DataProductInfoPatch(StrictModel):
    description: str | None = None
    frequency: str | None = None
    execution_date: str | None = None
    execution_time: str | None = None
    sources: list[str] | None = None
    components: list[str] | None = None
    developer: str | None = None


class DataProductOutputRowKey(StrictModel):
    schema_name: str = Field(
        ...,
        alias="schema",
        serialization_alias="schema",
        description="Output row schema key.",
    )
    table_name: str = Field(..., description="Output row table key.")


class DataProductOutputPatch(StrictModel):
    schema_name: str = Field(
        ...,
        alias="schema",
        serialization_alias="schema",
        description="Output row schema key.",
    )
    table_name: str = Field(..., description="Output row table key.")
    domain: str | None = None
    subdomain: str | None = None
    description: str | None = None
    partitioning: str | None = None


class DataProductOutputTablePatch(StrictModel):
    replace_all: list[DataProductOutput] | None = None
    append: list[DataProductOutput] = Field(default_factory=list)
    update: list[DataProductOutputPatch] = Field(default_factory=list)
    delete: list[DataProductOutputRowKey] = Field(default_factory=list)


class DataProductDagRowKey(StrictModel):
    name: str = Field(..., description="DAG row key.")


class DataProductDagRowPatch(StrictModel):
    name: str = Field(..., description="DAG row key.")
    documentation_link: str | None = None
    lifespan_link: str | None = None


class DataProductDagTablePatch(StrictModel):
    replace_all: list[DataProductDagRow] | None = None
    append: list[DataProductDagRow] = Field(default_factory=list)
    update: list[DataProductDagRowPatch] = Field(default_factory=list)
    delete: list[DataProductDagRowKey] = Field(default_factory=list)


class DataProductAdditionalInfoPatch(StrictModel):
    markdown_content: str | None = None
    assets: dict[str, AssetDefinition] | None = None


class DataProductPagePatch(StrictModel):
    info: DataProductInfoPatch | None = None
    outputs: DataProductOutputTablePatch | None = None
    dags: DataProductDagTablePatch | None = None
    assets: DataProductPageAssets | None = None
    additional_info: DataProductAdditionalInfoPatch | None = None
