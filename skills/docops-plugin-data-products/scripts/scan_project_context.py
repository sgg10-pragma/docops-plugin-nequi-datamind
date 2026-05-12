#!/usr/bin/env python3
"""Scan a target project repository and emit structured hints for DP creation.

The script is intentionally conservative: it extracts candidate metadata and
lists follow-up questions rather than claiming certainty about business fields.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Iterable


IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}
README_NAMES = {"readme", "readme.md", "readme.rst", "readme.txt"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif"}
DOC_SUFFIXES = {".md", ".rst", ".txt"}
METADATA_SUFFIXES = {".yml", ".yaml"}
COMPONENT_KEYWORDS = {
    "airflow": "airflow",
    "dbt": "dbt",
    "spark": "spark",
    "glue": "glue",
    "python": "python",
    "node": "node",
    "docker": "docker",
    "terraform": "terraform",
    "kubernetes": "kubernetes",
}


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.exists() or not repo.is_dir():
        parser.error(f"--repo must point to an existing directory: {repo}")

    summary = build_summary(repo)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Scan a target repository and emit JSON hints useful for building a "
            "`data.products` create_dp or update_dp payload."
        )
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path to the target repository to scan. Defaults to the current directory.",
    )
    return parser


def build_summary(repo: Path) -> dict:
    files = list(iter_repo_files(repo))
    readme_files = [path for path in files if path.name.lower() in README_NAMES]
    docs_files = [path for path in files if is_doc_file(path) and "docs" in path.parts]
    image_files = [path for path in files if path.suffix.lower() in IMAGE_SUFFIXES]
    airflow_dag_files = [
        path
        for path in files
        if path.suffix == ".py" and "airflow" in path.parts and "dags" in path.parts
    ]
    metadata_files = [
        path
        for path in files
        if path.suffix.lower() in METADATA_SUFFIXES
        and "metadata" in path.parts
        and path.name.endswith(("_metadata.yml", "_metadata.yaml"))
    ]
    manifest_files = [
        path
        for path in files
        if path.name
        in {
            "pyproject.toml",
            "package.json",
            "requirements.txt",
            "Dockerfile",
            "Makefile",
        }
        or path.name.startswith("requirements")
    ]

    text_sources = (
        readme_files[:3]
        + docs_files[:10]
        + manifest_files[:10]
        + airflow_dag_files[:4]
        + metadata_files[:6]
    )
    text_blob = "\n\n".join(read_text(path) for path in text_sources)
    github_remote = read_git_remote(repo)
    dag_infos = [parse_dag_info(path) for path in airflow_dag_files]
    dag_infos = [info for info in dag_infos if info["name"]]
    dag_candidates = sorted(info["name"] for info in dag_infos)
    components = sorted(find_components(files, text_blob))
    metadata_outputs = extract_metadata_outputs(metadata_files, dag_infos)
    candidate_sources = build_candidate_sources(dag_infos)
    architecture_images = sorted(
        str(path.relative_to(repo))
        for path in image_files
        if any(
            token in path.name.lower()
            for token in ("arch", "diagram", "flow", "design")
        )
    )
    service_id_candidates = sorted(
        set(re.findall(r"\b[A-Z]{2,}[0-9]{2,}\b", text_blob))
    )
    description = first_available_description(
        readme_files,
        dag_infos,
        metadata_outputs,
    )
    complete_dag_payloads = [
        {
            "name": info["name"],
            "documentation_link": info["documentation_link"],
            "lifespan_link": info["lifespan_link"],
        }
        for info in dag_infos
        if info["documentation_link"] and info["lifespan_link"]
    ]

    suggested_payload = {
        "command": {
            "type": "create_dp",
            "tribe_page_alias": None,
            "status": None,
            "platform": None,
            "page": {
                "name": repo.name.replace("-", " "),
                "service_id": (
                    service_id_candidates[0] if service_id_candidates else None
                ),
                "github_link": github_remote,
                "info": {
                    "description": description,
                    "frequency": None,
                    "execution_date": None,
                    "execution_time": None,
                    "sources": candidate_sources,
                    "components": components,
                    "developer": None,
                },
                "outputs": metadata_outputs,
                "dags": complete_dag_payloads,
                "assets": {
                    "arch_diagram": {
                        "source": {
                            "kind": "local_file",
                            "path": (
                                architecture_images[0] if architecture_images else None
                            ),
                            "relative_to": "input_dir",
                        },
                        "media_type": "image/png" if architecture_images else None,
                    }
                },
            },
        }
    }

    questions_to_confirm = [
        "¿Qué alias de tribu debe usarse como `tribe_page_alias`?",
        "¿Qué `status` debe quedar en el inventario?",
        "¿Qué `platform` debe quedar en el inventario?",
        "¿Cuál es la frecuencia, fecha de ejecución y hora reales?",
    ]
    if not github_remote:
        questions_to_confirm.append("¿Cuál es el URL real del repositorio GitHub?")
    if not architecture_images:
        questions_to_confirm.append(
            "¿Cuál es la ruta local del diagrama de arquitectura para `arch_diagram`?"
        )
    if not service_id_candidates:
        questions_to_confirm.append("¿Cuál es el `service_id` de este Data Product?")
    if not dag_candidates:
        questions_to_confirm.append(
            "¿Existen DAGs que deban quedar documentados en la página?"
        )
    elif any(
        not info["documentation_link"] or not info["lifespan_link"]
        for info in dag_infos
    ):
        questions_to_confirm.append(
            "Algunos DAGs fueron detectados sin links completos de documentación y hoja de vida. ¿Quieres que esos DAGs se omitan hasta confirmar URLs reales?"
        )
    if candidate_sources and any("${ENV_MESH}" in item for item in candidate_sources):
        questions_to_confirm.append(
            "¿Qué entorno real debe usarse para materializar las bases `${ENV_MESH}` (por ejemplo `dev`, `qc`, `pdn` o `datalab`)?"
        )
    if not metadata_outputs:
        questions_to_confirm.append(
            "¿Qué outputs concretos deben declararse en la página del Data Product?"
        )

    return {
        "repo_path": str(repo),
        "repo_name": repo.name,
        "github_remote": github_remote,
        "candidate_description": description,
        "candidate_components": components,
        "candidate_dag_names": dag_candidates,
        "candidate_dag_links": [
            {
                "name": info["name"],
                "documentation_link": info["documentation_link"],
                "lifespan_link": info["lifespan_link"],
            }
            for info in dag_infos
        ],
        "candidate_outputs": metadata_outputs,
        "candidate_sources_strings": candidate_sources,
        "candidate_architecture_images": architecture_images,
        "service_id_candidates": service_id_candidates,
        "manifests_found": [
            str(path.relative_to(repo)) for path in manifest_files[:20]
        ],
        "docs_found": [str(path.relative_to(repo)) for path in docs_files[:20]],
        "airflow_dags_found": [
            str(path.relative_to(repo)) for path in airflow_dag_files[:20]
        ],
        "metadata_files_found": [
            str(path.relative_to(repo)) for path in metadata_files[:20]
        ],
        "readmes_found": [str(path.relative_to(repo)) for path in readme_files[:10]],
        "suggested_command": "create_dp",
        "suggested_payload": suggested_payload,
        "questions_to_confirm": questions_to_confirm,
    }


def iter_repo_files(root: Path) -> Iterable[Path]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in IGNORE_DIRS]
        base = Path(dirpath)
        for filename in filenames:
            yield base / filename


def is_doc_file(path: Path) -> bool:
    return path.suffix.lower() in DOC_SUFFIXES


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:12000]
    except OSError:
        return ""


def first_paragraph(path: Path) -> str | None:
    text = read_text(path)
    if not text:
        return None
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        if all(line.startswith("#") for line in lines):
            continue
        paragraph = " ".join(line for line in lines if not line.startswith("#"))
        if paragraph:
            return paragraph[:500]
    return None


def first_available_description(
    readme_files: list[Path],
    dag_infos: list[dict],
    metadata_outputs: list[dict],
) -> str | None:
    for info in dag_infos:
        if info["summary"]:
            return info["summary"]
    for readme_file in readme_files:
        paragraph = first_paragraph(readme_file)
        if paragraph:
            return paragraph
    for output in metadata_outputs:
        if output.get("description"):
            return output["description"]
    return None


def read_git_remote(repo: Path) -> str | None:
    config_path = repo / ".git" / "config"
    if not config_path.is_file():
        return None
    text = read_text(config_path)
    match = re.search(r"url\s*=\s*(.+)", text)
    return match.group(1).strip() if match else None


def find_dag_candidates(files: list[Path], text_blob: str) -> set[str]:
    candidates = {
        path.stem
        for path in files
        if "dag" in path.stem.lower() or "dags" in path.parts
    }
    candidates.update(re.findall(r"\bdag[_-][A-Za-z0-9_-]+\b", text_blob))
    return {candidate for candidate in candidates if candidate}


def parse_dag_info(path: Path) -> dict[str, str | list[str] | None]:
    text = read_text(path)
    domain = extract_assignment(text, "DOMAIN")
    subdomain = extract_assignment(text, "SUBDOMAIN")
    country = extract_assignment(text, "COUNTRY")
    raw_database = normalize_template_string(
        first_match(
            text,
            [
                r'RAW_DATABASE\s*=\s*f"([^"]+)"',
                r'RAW_DATABASE\s*=\s*"([^"]+)"',
            ],
        ),
        domain=domain,
        subdomain=subdomain,
        country=country,
    )
    transform_database = normalize_template_string(
        first_match(
            text,
            [
                r'(co_[^"\n]*analytics_[^"\n]*_rl)',
                r'(co_[^"\n]*datalab_pdn)',
            ],
        ),
        domain=domain,
        subdomain=subdomain,
        country=country,
    )
    transform_table = normalize_template_string(
        first_match(
            text,
            [
                r'TRANSFORM_TABLE\s*=\s*f"([^"]+)"',
                r'TRANSFORM_TABLE\s*=\s*"([^"]+)"',
            ],
        ),
        domain=domain,
        subdomain=subdomain,
        country=country,
    )
    validation_tables = sorted(set(re.findall(r'"table_name"\s*:\s*"([^"]+)"', text)))

    return {
        "name": path.stem,
        "summary": extract_dag_summary(text),
        "documentation_link": extract_link_from_heading(text, "LINK DE DOCUMENTACION"),
        "lifespan_link": extract_link_from_heading(text, "LINK DE HOJA DE VIDA"),
        "domain": domain.lower() if domain else None,
        "subdomain": subdomain.lower() if subdomain else None,
        "country": country.lower() if country else None,
        "raw_database": raw_database,
        "transform_database": transform_database,
        "transform_table": transform_table,
        "validation_tables": validation_tables,
    }


def extract_metadata_outputs(
    metadata_files: list[Path], dag_infos: list[dict]
) -> list[dict]:
    domain = next((info["domain"] for info in dag_infos if info["domain"]), None)
    subdomain = next(
        (info["subdomain"] for info in dag_infos if info["subdomain"]), None
    )
    outputs_by_key: dict[tuple[str | None, str], dict] = {}
    for path in metadata_files:
        text = read_text(path)
        description = first_match(
            text,
            [r'^description:\s*"([^"]+)"', r"^description:\s*'([^']+)'"],
            flags=re.M,
        )
        columns = re.findall(r"^\s*-\s*name:\s*([A-Za-z0-9_]+)\s*$", text, re.M)
        partition_columns = [
            column for column in columns if column in {"year", "month", "day"}
        ]
        table_name = infer_output_table_name(path)
        schema = infer_output_schema(table_name)
        outputs_by_key[(schema, table_name)] = {
            "domain": domain,
            "subdomain": subdomain,
            "schema": schema,
            "table_name": table_name,
            "description": description,
            "partitioning": (
                ",".join(partition_columns) if partition_columns else "none"
            ),
        }
    return list(outputs_by_key.values())


def build_candidate_sources(dag_infos: list[dict]) -> list[str]:
    sources: list[str] = []
    for info in dag_infos:
        raw_database = info.get("raw_database")
        for table_name in info.get("validation_tables") or []:
            if raw_database:
                sources.append(
                    f"awsdatacatalog: {raw_database}.{table_name} - Validation source declared in the Airflow DAG."
                )
        transform_database = info.get("transform_database")
        transform_table = info.get("transform_table")
        if transform_database and transform_table:
            sources.append(
                f"awsdatacatalog: {transform_database}.{transform_table} - Transform output declared in the Airflow DAG."
            )
    return sorted(dict.fromkeys(sources))


def extract_dag_summary(text: str) -> str | None:
    docstring_match = re.search(r'^\s*"""(.*?)"""', text, re.S | re.M)
    if not docstring_match:
        return None
    lines = [
        line.strip() for line in docstring_match.group(1).splitlines() if line.strip()
    ]
    summary_lines = [
        line
        for line in lines
        if not line.startswith("####")
        and not line.startswith("[")
        and not line.startswith("Team:")
    ]
    return " ".join(summary_lines[:3]) or None


def extract_link_from_heading(text: str, heading: str) -> str | None:
    pattern = re.compile(
        rf"{re.escape(heading)}.*?\[[^\]]+\]\(\s*(https?://.*?)\s*\)",
        re.S | re.IGNORECASE,
    )
    match = pattern.search(text)
    if not match:
        return None
    return re.sub(r"\s+", "", match.group(1))


def extract_assignment(text: str, name: str) -> str | None:
    return first_match(text, [rf'^\s*{re.escape(name)}\s*=\s*"([^"]+)"'], flags=re.M)


def normalize_template_string(
    template: str | None,
    *,
    domain: str | None = None,
    subdomain: str | None = None,
    country: str | None = None,
) -> str | None:
    if template is None:
        return None
    replacements = {
        "{DOMAIN.lower()}": (domain or "${DOMAIN}").lower() if domain else "${DOMAIN}",
        "{SUBDOMAIN.lower()}": (
            (subdomain or "${SUBDOMAIN}").lower() if subdomain else "${SUBDOMAIN}"
        ),
        "{COUNTRY.lower()}": (
            (country or "${COUNTRY}").lower() if country else "${COUNTRY}"
        ),
        "{ENV_MESH}": "${ENV_MESH}",
        "{ENV}": "${ENV}",
    }
    normalized = template
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)
    return normalized


def infer_output_table_name(path: Path) -> str:
    stem = path.stem
    if stem.endswith("_metadata"):
        return stem[: -len("_metadata")]
    return stem


def infer_output_schema(table_name: str) -> str:
    return "output" if "export" in table_name.lower() else "analytics"


def first_match(text: str, patterns: list[str], *, flags: int = 0) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags)
        if match:
            return match.group(1)
    return None


def find_components(files: list[Path], text_blob: str) -> set[str]:
    file_names = "\n".join(str(path).lower() for path in files)
    haystack = f"{file_names}\n{text_blob.lower()}"
    return {
        component
        for keyword, component in COMPONENT_KEYWORDS.items()
        if keyword in haystack
    }


if __name__ == "__main__":
    raise SystemExit(main())
