from docops_sdk.contracts import PluginManifest, PluginResourceProvider
from docops_sdk.domain import ChangeSet, ExecutionContext, ProviderCapability

from data_products.models import DataProductsConfig, DataProductsInput
from data_products.utils import PackageResourceProvider

from .helpers.validation import validate_config, validate_input
from .plans.registry import build_changeset, resolve_required_ref_aliases


class DataProductsPlugin:
    manifest = PluginManifest.for_current_api(
        plugin_id="data.products",
        display_name="Data Products",
        version="1.1.0",
        description=(
            "Creates tribe pages, provisions child Data Product pages, and updates "
            "managed Markdown sections for DataProducts documentation."
        ),
        required_capabilities={
            ProviderCapability.READ_DOCUMENT,
            ProviderCapability.UPDATE_DOCUMENT,
            ProviderCapability.CREATE_CHILD_DOCUMENT,
            ProviderCapability.HIERARCHICAL_PAGES,
            ProviderCapability.VERSION_CHECK,
        },
    )

    def __init__(self, resources: PluginResourceProvider | None = None) -> None:
        self.resources = resources or PackageResourceProvider("data_products")

    def get_config_model(self):
        return DataProductsConfig

    def get_input_model(self):
        return DataProductsInput

    def required_ref_aliases(self, plugin_config, input_data) -> set[str]:
        config = validate_config(plugin_config)
        payload = validate_input(input_data)
        return resolve_required_ref_aliases(config, payload.command)

    def plan(self, ctx: ExecutionContext) -> ChangeSet:
        config = validate_config(ctx.plugin_config)
        payload = validate_input(ctx.input_data)
        return build_changeset(
            ctx,
            config,
            payload.command,
            resources=self.resources,
            manifest=self.manifest,
        )
