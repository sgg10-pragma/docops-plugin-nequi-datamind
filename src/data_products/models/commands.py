from typing import Annotated, Literal

from pydantic import Field

from .base import StrictModel
from .patches import DataProductPagePatch
from .common import DEFAULT_PURPOSE, LinkStrategy
from .content import InventoryRow, DataProductPageCreate


class CreateTribeCommand(StrictModel):
    type: Literal["create_tribe"] = "create_tribe"
    tribe_name: str = Field(..., description="Name of the tribe page to create.")
    parent_alias: str | None = Field(
        default=None, description="Alias of the parent page where the tribe will live."
    )
    cell_name: str = Field(default="Data Mind", description="Cell shown in the page.")
    purpose: str = Field(default=DEFAULT_PURPOSE, description="Narrative page purpose.")
    inventory: list[InventoryRow] = Field(
        default_factory=list, description="Optional initial inventory seed rows."
    )


class CreateDpCommand(StrictModel):
    type: Literal["create_dp"] = "create_dp"
    tribe_page_alias: str = Field(
        ..., description="Alias of the existing tribe page to update."
    )
    status: str = Field(..., description="Inventory status for the new Data Product.")
    platform: str = Field(
        ..., description="Inventory platform for the new Data Product."
    )
    page: DataProductPageCreate = Field(
        ..., description="Initial content for the child DP page."
    )
    child_title: str | None = Field(
        default=None, description="Optional child title override for the wiki page."
    )
    inventory_name: str | None = Field(
        default=None,
        description="Optional inventory row name when it should differ from the page title.",
    )
    documentation_path: str | None = Field(
        default=None,
        description="Explicit documentation link target for the tribe inventory table.",
    )
    documentation_link_label: str | None = Field(
        default=None, description="Optional documentation link label override."
    )
    link_strategy: LinkStrategy | None = Field(
        default=None,
        description="Fallback strategy used when documentation_path is omitted.",
    )


class UpdateDpCommand(StrictModel):
    type: Literal["update_dp"] = "update_dp"
    dp_page_alias: str = Field(..., description="Alias of the child DP page to update.")
    patch: DataProductPagePatch = Field(
        ..., description="Partial managed-content patch to apply."
    )


CommandModel = Annotated[
    CreateTribeCommand | CreateDpCommand | UpdateDpCommand,
    Field(discriminator="type"),
]
