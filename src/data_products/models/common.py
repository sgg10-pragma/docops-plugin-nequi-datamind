from typing import Annotated, Literal

from pydantic import Field

from .base import StrictModel

DEFAULT_PURPOSE = (
    "Esta pagina reúne el inventario oficial de los modelos desarrollados y "
    "administrados por nuestra célula para garantizar la trazabilidad y el "
    "gobierno de datos en la Celula DataProducts."
)
DP_ARCHITECTURE_ASSET_KEY = "arch_diagram"

LinkStrategy = Literal["explicit_path", "parent_remote_url", "derived_child_path"]


class MarkdownLink(StrictModel):
    label: str = Field(..., description="Visible label rendered in Markdown.")
    target: str = Field(..., description="Target URL or provider path.")
