from pydantic import Field, ConfigDict
from docops_sdk.domain import AssetPolicy
from docops_sdk.contracts import PluginConfigModel, PluginInputModel

from .common import LinkStrategy
from .commands import CommandModel
from .content import DataProductPageAssets


class DataProductsConfig(PluginConfigModel):
    model_config = ConfigDict(extra="forbid")

    tribe_template_path: str = Field(
        default="resources/templates/dataproducts-new-tribe-page.jinja",
        description="Relative path of the tribe Jinja template.",
    )
    dp_template_path: str = Field(
        default="resources/templates/dataproducts-new-dp-page.jinja",
        description="Relative path of the Data Product Jinja template.",
    )
    inventory_block_name: str = Field(
        default="inventory", description="Managed block name for the tribe inventory."
    )
    dp_info_block_name: str = Field(
        default="dp-info", description="Managed block name for the main DP section."
    )
    dp_outputs_block_name: str = Field(
        default="dp-outputs", description="Managed block name for the outputs table."
    )
    dp_dags_block_name: str = Field(
        default="dp-dags-docs",
        description="Managed block name for the DAG documentation table.",
    )
    dp_architecture_block_name: str = Field(
        default="dp-architecture",
        description="Managed block name for the architecture diagram section.",
    )
    dp_additional_info_block_name: str = Field(
        default="dp-additional-info",
        description="Managed block name for the additional info section.",
    )
    default_tribe_parent_alias: str | None = Field(
        default=None,
        description="Default parent alias used when create_tribe omits parent_alias.",
    )
    default_documentation_link_label: str = Field(
        default="Ver Documentación",
        description="Default label for the inventory documentation link.",
    )
    default_link_strategy: LinkStrategy = Field(
        default="parent_remote_url",
        description="Fallback strategy used to build inventory links for child pages.",
    )
    strict_managed_blocks: bool = Field(
        default=True,
        description="When true, missing managed blocks are warned and not created silently.",
    )
    asset_policy: AssetPolicy = Field(
        default_factory=AssetPolicy,
        description="Policy used by the host when resolving local asset sources.",
    )
    default_dp_assets: DataProductPageAssets = Field(
        default_factory=DataProductPageAssets,
        description="Default DP asset declarations applied when create_dp omits them.",
    )


class DataProductsInput(PluginInputModel):
    model_config = ConfigDict(extra="forbid")

    command: CommandModel = Field(..., description="Command-style payload for the run.")
