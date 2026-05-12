from pydantic import Field

from .base import StrictModel
from .content import InventoryRow, DataProductInfo, DataProductOutput, DataProductDagRow


class ManagedBlock(StrictModel):
    name: str
    body: str
    start_marker: str
    end_marker: str
    attributes: dict[str, str] = Field(default_factory=dict)
    span_start: int
    span_end: int


class TribePageDocument(StrictModel):
    tribe_name: str | None = None
    cell_name: str | None = None
    purpose: str | None = None
    inventory: list[InventoryRow] = Field(default_factory=list)
    blocks: dict[str, ManagedBlock] = Field(default_factory=dict)
    raw_content: str = Field(default="")


class DataProductPageDocument(StrictModel):
    name: str | None = None
    service_id: str | None = None
    github_link: str | None = None
    info: DataProductInfo | None = None
    additional_info: str | None = None
    outputs: list[DataProductOutput] = Field(default_factory=list)
    dags: list[DataProductDagRow] = Field(default_factory=list)
    blocks: dict[str, ManagedBlock] = Field(default_factory=dict)
    raw_content: str = Field(default="")
