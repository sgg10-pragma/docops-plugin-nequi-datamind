from importlib import resources
from importlib.abc import Traversable
from pathlib import PurePosixPath

from wikiops_sdk.contracts import PluginResourceProvider


class PackageResourceProvider(PluginResourceProvider):
    """Resource provider backed by Python package resources."""

    def __init__(self, package: str) -> None:
        self.package = package

    def _resource_path(self, relative_path: str) -> Traversable:
        root = resources.files(self.package)
        parts = self._normalize_path(relative_path, allow_empty=True)
        current = root
        for part in parts:
            current = current.joinpath(part)
        return current

    @staticmethod
    def _normalize_path(
        relative_path: str, *, allow_empty: bool = False
    ) -> tuple[str, ...]:
        path = PurePosixPath(relative_path)
        if path.is_absolute():
            raise ValueError("Plugin resource paths must be relative.")

        parts = tuple(part for part in path.parts if part not in ("", "."))
        if any(part == ".." for part in parts):
            raise ValueError(
                "Plugin resource paths must not traverse parent directories."
            )
        if not parts and not allow_empty:
            raise ValueError("Plugin resource path must not be empty.")
        return parts

    def _iter_files(self, base: Traversable, prefix: str) -> list[str]:
        if base.is_file():
            return [prefix]
        if not base.is_dir():
            return []

        entries: list[str] = []
        for child in base.iterdir():
            child_prefix = f"{prefix}/{child.name}" if prefix else child.name
            if child.is_file():
                entries.append(child_prefix)
                continue
            entries.extend(self._iter_files(child, child_prefix))
        return entries

    def has(self, relative_path: str) -> bool:
        try:
            resource = self._resource_path(relative_path)
        except ValueError:
            return False
        return resource.is_file() or resource.is_dir()

    def read_text(self, relative_path: str, encoding: str = "utf-8") -> str:
        resource = self._resource_path(relative_path)
        if not resource.is_file():
            raise FileNotFoundError(
                f"Plugin resource '{relative_path}' was not found in package '{self.package}'."
            )
        return resource.read_text(encoding=encoding)

    def read_bytes(self, relative_path: str) -> bytes:
        resource = self._resource_path(relative_path)
        if not resource.is_file():
            raise FileNotFoundError(
                f"Plugin resource '{relative_path}' was not found in package '{self.package}'."
            )
        return resource.read_bytes()

    def list(self, prefix: str = "") -> list[str]:
        base = self._resource_path(prefix)
        if not base.is_file() and not base.is_dir():
            return []
        return sorted(self._iter_files(base, prefix))
