from pathlib import Path
import sys
from typing import Any

import pytest


ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from data_products.models import (  # noqa: E402
    CreateTribeCommand,
    DataProductAdditionalInfo,
    DataProductDagRow,
    DataProductInfo,
    DataProductOutput,
    DataProductPageCreate,
    InventoryRow,
    MarkdownLink,
)
from data_products.plugin import DataProductsPlugin  # noqa: E402
from data_products.rendering import (
    render_new_dp_page,
    render_new_tribe_page,
)  # noqa: E402
from data_products.utils import PackageResourceProvider  # noqa: E402
from docops_sdk.domain import (  # noqa: E402
    AssetDefinition,
    Document,
    DocumentRef,
    DocumentVersion,
    ExecutionContext,
    RefKind,
)


@pytest.fixture
def resources() -> PackageResourceProvider:
    return PackageResourceProvider("data_products")


@pytest.fixture
def plugin(resources: PackageResourceProvider) -> DataProductsPlugin:
    return DataProductsPlugin(resources)


@pytest.fixture
def asset_definition():
    def _build(path: str, *, media_type: str = "image/png") -> AssetDefinition:
        return AssetDefinition.model_validate(
            {
                "source": {
                    "kind": "local_file",
                    "path": path,
                    "relative_to": "input_dir",
                },
                "media_type": media_type,
            }
        )

    return _build


@pytest.fixture
def ref():
    def _build(path: str) -> DocumentRef:
        return DocumentRef(
            provider="azure_devops_wiki",
            kind=RefKind.PATH,
            locator={"path": path},
        )

    return _build


@pytest.fixture
def make_dp_page(asset_definition):
    def _build(**overrides: Any) -> DataProductPageCreate:
        page = DataProductPageCreate(
            name="modelo de comisiones",
            service_id="NE001",
            github_link="https://github.com/<user|company>/modelo-comisiones",
            info=DataProductInfo(
                description="Calcula las comisiones generadas por transaccion.",
                frequency="Diario",
                execution_date="Todos los dias",
                execution_time="02:00 AM",
                sources=["transactions"],
                components=["dag_commissions"],
                developer="Data Mind",
            ),
            outputs=[
                DataProductOutput(
                    domain="finance",
                    subdomain="commissions",
                    schema="curated",
                    table_name="commissions_daily",
                    description="Comisiones diarias.",
                    partitioning="execution_date",
                )
            ],
            dags=[
                DataProductDagRow(
                    name="dag_commissions",
                    documentation_link="https://example.test/dag-docs",
                    lifespan_link="https://example.test/dag-life",
                )
            ],
            assets={
                "arch_diagram": asset_definition(
                    "./trusted-assets/modelo-comisiones-arquitectura.png"
                )
            },
            additional_info=DataProductAdditionalInfo(
                markdown_content=(
                    "## Notas operativas\n"
                    "![Flujo principal](asset://main-flow)\n\n"
                    "![Arquitectura de referencia](asset://arch_diagram)"
                ),
                assets={
                    "main-flow": asset_definition(
                        "./trusted-assets/modelo-comisiones-main-flow.png"
                    )
                },
            ),
        )
        payload = page.model_dump(by_alias=True)
        payload.update(overrides)
        return DataProductPageCreate.model_validate(payload)

    return _build


@pytest.fixture
def tribe_command() -> CreateTribeCommand:
    return CreateTribeCommand(
        tribe_name="Core",
        inventory=[
            InventoryRow(
                name="Modelo de comisiones",
                status="🟢Activo",
                platform="MESH",
                description="Modelo de comisiones por transaccion.",
                frequency="Diario",
                execution_date="Todos los dias",
                execution_time="02:00 AM",
                service_id="NE001",
                documentation_link=MarkdownLink(
                    label="Ver Documentación",
                    target="https://example.test/wiki/comisiones",
                ),
            )
        ],
    )


@pytest.fixture
def tribe_doc(
    resources: PackageResourceProvider, tribe_command: CreateTribeCommand, ref
):
    return Document(
        ref=ref("/Core"),
        title="Core",
        content=render_new_tribe_page(
            resources,
            "resources/templates/dataproducts-new-tribe-page.jinja",
            tribe_command,
        ),
        version=DocumentVersion(etag='"v1"'),
        metadata={
            "remote_url": "https://dev.azure.com/<user|company>/core/_wiki/wikis/wiki?pagePath=/Core"
        },
    )


@pytest.fixture
def dp_page(make_dp_page) -> DataProductPageCreate:
    return make_dp_page()


@pytest.fixture
def dp_doc(resources: PackageResourceProvider, dp_page: DataProductPageCreate, ref):
    return Document(
        ref=ref("/Core/modelo de comisiones"),
        title="modelo de comisiones",
        content=render_new_dp_page(
            resources,
            "resources/templates/dataproducts-new-dp-page.jinja",
            dp_page,
        ),
        version=DocumentVersion(etag='"v1"'),
    )


@pytest.fixture
def execution_context():
    def _build(
        *,
        plugin_config: dict[str, Any] | None = None,
        input_data: dict[str, Any] | None = None,
        documents: dict[str, Any] | None = None,
        refs: dict[str, Any] | None = None,
    ) -> ExecutionContext:
        return ExecutionContext(
            run_id="run-001",
            profile_name="default",
            provider_name="azure-devops",
            dry_run=True,
            refs=refs or {},
            documents=documents or {},
            plugin_config=plugin_config or {},
            input_data=input_data or {},
            runtime_vars={},
        )

    return _build
