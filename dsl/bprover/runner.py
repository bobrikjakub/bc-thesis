from __future__ import annotations

import os
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


@dataclass(frozen=True)
class RunResult:
    returncode: int

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def _format_cmd(cmd: Sequence[str]) -> str:
    return " ".join(shlex.quote(c) for c in cmd)


def run_cmd(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    check: bool = True,
    echo: bool = True,
) -> RunResult:
    if echo:
        print(f"$ {_format_cmd(cmd)}")

    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)

    p = subprocess.run(
        list(cmd),
        cwd=str(cwd) if cwd else None,
        env=merged_env,
        check=False,
    )

    if check and p.returncode != 0:
        raise subprocess.CalledProcessError(p.returncode, cmd)

    return RunResult(returncode=p.returncode)


def ensure_exists(path: Path, kind: str = "file") -> None:
    if kind == "file" and not path.is_file():
        raise FileNotFoundError(f"Expected file not found: {path}")
    if kind == "dir" and not path.is_dir():
        raise FileNotFoundError(f"Expected directory not found: {path}")


def require_env_vars(names: Iterable[str]) -> dict[str, str]:
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise EnvironmentError(
            "Missing required environment variables: "
            + ", ".join(missing)
            + "\nMake sure your KEVM/EVM include paths are exported, e.g.:\n"
              "  export EVM_INC1=...\n"
              "  export EVM_INC2=...\n"
        )
    return {n: os.environ[n] for n in names}