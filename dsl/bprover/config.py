from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectLayout:
    root: Path
    scripts_dir: Path
    specs_dir: Path
    contracts_dir: Path
    out_dir: Path
    build_dir: Path

    @staticmethod
    def from_root(root: Path) -> "ProjectLayout":
        return ProjectLayout(
            root=root,
            scripts_dir=root / "scripts",
            specs_dir=root / "specs",
            contracts_dir=root / "contracts",
            out_dir=root / "out",
            build_dir=root / "build",
        )


def find_repo_root(start: Path | None = None) -> Path:
    cur = (start or Path.cwd()).resolve()
    for p in [cur, *cur.parents]:
        if (p / "pyproject.toml").exists():
            return p
    raise FileNotFoundError(
        "Could not find repository root (pyproject.toml not found). "
        "Run this command inside the project directory."
    )