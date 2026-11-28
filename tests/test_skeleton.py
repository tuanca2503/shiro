"""Kiểm tra khung package: import được, và thư mục dự trù không bị thêm code (ADR-022)."""

import importlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

PACKAGES = [
    "shiro",
    "shiro.core",
    "shiro.runtime",
    "shiro.providers",
    "shiro.context",
    "shiro.planning",
    "shiro.tools",
    "shiro.skills",
    "shiro.execution",
    "shiro.evaluation",
    "shiro.security",
    "shiro.multi_agent",
    "shiro.interfaces",
    "shiro.interfaces.http",
    "shiro.platform",
    "shiro.platform.windows",
]

RESERVED_DIRS = [
    ROOT / "shiro" / "interfaces" / "cli",
    ROOT / "shiro" / "platform" / "posix",
]


@pytest.mark.parametrize("name", PACKAGES)
def test_package_importable(name: str) -> None:
    importlib.import_module(name)


@pytest.mark.parametrize("directory", RESERVED_DIRS, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_reserved_dir_only_has_readme(directory: Path) -> None:
    files = sorted(p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file())
    rel = directory.relative_to(ROOT).as_posix()
    assert files == ["README.md"], (
        f"{rel}/ là thư mục dự trù (ADR-022), chỉ được chứa README.md; đang có: {files}"
    )
