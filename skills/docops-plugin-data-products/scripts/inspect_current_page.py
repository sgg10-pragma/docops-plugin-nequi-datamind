#!/usr/bin/env python3
"""Parse current wiki page markdown using the plugin's own parser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from data_products.parser.blocks import extract_managed_block  # noqa: E402
from data_products.parser.documents import (
    parse_dp_page,
    parse_tribe_page,
)  # noqa: E402
from data_products.plugin.helpers.assets import extract_asset_image_keys  # noqa: E402


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    content = load_content(parser, args)

    if args.kind == "tribe":
        payload = inspect_tribe(args, content)
    else:
        payload = inspect_dp(args, content)

    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Parse current wiki page markdown with the real data.products parser "
            "and emit a structured JSON summary."
        )
    )
    parser.add_argument(
        "--kind",
        required=True,
        choices=("tribe", "dp"),
        help="Which page model to parse.",
    )
    parser.add_argument(
        "--input-file",
        help="Path to a markdown file. If omitted, the script reads from stdin.",
    )
    parser.add_argument(
        "--inventory-block-name",
        default="inventory",
        help="Managed block name used for tribe inventory parsing.",
    )
    parser.add_argument("--info-block-name", default="dp-info")
    parser.add_argument("--outputs-block-name", default="dp-outputs")
    parser.add_argument("--dags-block-name", default="dp-dags-docs")
    parser.add_argument("--additional-info-block-name", default="dp-additional-info")
    parser.add_argument("--architecture-block-name", default="dp-architecture")
    return parser


def load_content(parser: argparse.ArgumentParser, args: argparse.Namespace) -> str:
    if args.input_file:
        path = Path(args.input_file)
        if not path.is_file():
            parser.error(f"--input-file must point to an existing file: {path}")
        return path.read_text(encoding="utf-8")

    data = sys.stdin.read()
    if not data:
        parser.error("Provide --input-file or pipe markdown content via stdin.")
    return data


def inspect_tribe(args: argparse.Namespace, content: str) -> dict:
    document = parse_tribe_page(content, inventory_block_name=args.inventory_block_name)
    inventory_block = document.blocks.get(args.inventory_block_name)
    return {
        "kind": "tribe",
        "tribe_name": document.tribe_name,
        "cell_name": document.cell_name,
        "purpose": document.purpose,
        "blocks_present": sorted(document.blocks),
        "blocks_missing": [] if inventory_block else [args.inventory_block_name],
        "inventory_rows": [row.model_dump() for row in document.inventory],
        "inventory_row_count": len(document.inventory),
    }


def inspect_dp(args: argparse.Namespace, content: str) -> dict:
    document = parse_dp_page(
        content,
        info_block_name=args.info_block_name,
        outputs_block_name=args.outputs_block_name,
        dags_block_name=args.dags_block_name,
        additional_info_block_name=args.additional_info_block_name,
    )
    architecture_block = extract_managed_block(content, args.architecture_block_name)
    additional_info_keys = (
        sorted(extract_asset_image_keys(document.additional_info))
        if document.additional_info
        else []
    )
    architecture_keys = (
        sorted(extract_asset_image_keys(architecture_block.body))
        if architecture_block
        else []
    )
    present_blocks = sorted(
        set(document.blocks)
        | ({architecture_block.name} if architecture_block else set())
    )
    missing_blocks = [
        name
        for name in (
            args.info_block_name,
            args.outputs_block_name,
            args.dags_block_name,
            args.additional_info_block_name,
            args.architecture_block_name,
        )
        if name not in present_blocks
    ]

    return {
        "kind": "dp",
        "name": document.name,
        "service_id": document.service_id,
        "github_link": document.github_link,
        "blocks_present": present_blocks,
        "blocks_missing": missing_blocks,
        "info": document.info.model_dump() if document.info else None,
        "outputs": [row.model_dump(by_alias=True) for row in document.outputs],
        "outputs_count": len(document.outputs),
        "dags": [row.model_dump() for row in document.dags],
        "dags_count": len(document.dags),
        "additional_info": {
            "markdown_content": document.additional_info,
            "referenced_image_asset_keys": additional_info_keys,
        },
        "architecture": {
            "present": architecture_block is not None,
            "body": architecture_block.body if architecture_block else None,
            "referenced_image_asset_keys": architecture_keys,
        },
    }


if __name__ == "__main__":
    raise SystemExit(main())
