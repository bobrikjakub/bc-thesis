from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .config import ProjectLayout, find_repo_root
from .runner import ensure_exists, require_env_vars, run_cmd


NEW_SPEC_TEMPLATE = '''spec = {
    # K module name — use uppercase with hyphens, e.g. "MY-CONTRACT-SPEC"
    "module": "SPEC-NAME",

    # Always include "VERIFICATION"; add other shared modules if needed
    "imports": ["VERIFICATION"],

    # Path to the compiled contract bytecode (.bin-runtime file)
    "artifact": {
        "bin_runtime_file": "specs/build/MyContract.bin-runtime"
    },

    # Symbolic variables used in this spec and their EVM types.
    # Supported types: "address", "uint256"
    "symbols": {
    },

    # Storage layout of the contract.
    # Run `bprover import-layout --contract MyContract` and paste the output here.
    "layout": {
    },

    # Pin the program counter to 0 at the start of execution (default: true)
    "pinEntry": True,

    # Enable gas accounting during proof (default: false)
    "useGas": False,

    # List of claims to prove. Each claim describes one function call scenario.
    "claims": [
    ],
}
'''


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.path).resolve()
    root.mkdir(parents=True, exist_ok=True)

    for d in ["bprover", "scripts", "specs", "contracts", "build", "out"]:
        (root / d).mkdir(parents=True, exist_ok=True)

    print(f"Initialized project at: {root}")
    return 0


def cmd_new_spec(args: argparse.Namespace) -> int:
    root = find_repo_root()
    layout = ProjectLayout.from_root(root)

    out = Path(args.out) if args.out else (layout.specs_dir / f"{args.name}.py")
    if not out.is_absolute():
        out = (root / out).resolve()

    out.parent.mkdir(parents=True, exist_ok=True)

    module_name = args.module if args.module else args.name.upper().replace("-", "_")
    text = NEW_SPEC_TEMPLATE.replace("SPEC-NAME", module_name)

    out.write_text(text, encoding="utf-8")
    print(f"Created minimal DSL spec: {out}")
    return 0



def cmd_emit(args: argparse.Namespace) -> int:
    root = find_repo_root()
    layout = ProjectLayout.from_root(root)

    compile_py = layout.scripts_dir / "compile_spec.py"
    ensure_exists(compile_py, "file")

    src = Path(args.spec).resolve()
    ensure_exists(src, "file")

    out_k = (Path(args.out) if args.out else (layout.specs_dir / (src.stem + ".k"))).resolve()
    out_k.parent.mkdir(parents=True, exist_ok=True)

    print(f"[emit] repo root: {root}")
    print(f"[emit] input:     {src}")
    print(f"[emit] output:    {out_k}")

    cmd = ["python3", str(compile_py), str(src), str(out_k)]
    res = run_cmd(cmd, cwd=root, check=False)

    if res.returncode != 0:
        raise RuntimeError(
            "compile_spec.py failed.\n"
            f"Command: {' '.join(cmd)}\n"
            f"Exit code: {res.returncode}"
        )

    if not out_k.is_file():
        raise FileNotFoundError(f"Expected emitted file was not created: {out_k}")

    print(f"Emitted: {out_k}")
    return 0


def cmd_compile(args: argparse.Namespace) -> int:
    root = find_repo_root()

    spec_k = Path(args.spec).resolve() if args.spec else (root / "specs" / "verification.k").resolve()
    ensure_exists(spec_k, "file")

    definition = Path(args.definition).resolve() if args.definition else (root / "definition").resolve()

    print(f"[compile] repo root: {root}")
    print(f"[compile] spec:      {spec_k}")
    print(f"[compile] output:    {definition}")

    if definition.exists():
        shutil.rmtree(definition)
    definition.mkdir(parents=True, exist_ok=True)

    cmd = [
        "kevm",
        "kompile-spec",
        str(spec_k),
        "--main-module",
        args.main_module,
        "--output",
        str(definition),
    ]

    if args.extra:
        cmd.extend(args.extra)

    res = run_cmd(cmd, cwd=root, check=False)
    return res.returncode


def cmd_prove(args: argparse.Namespace) -> int:
    root = find_repo_root()

    spec_k = Path(args.spec).resolve()
    ensure_exists(spec_k, "file")

    definition = Path(args.definition).resolve() if args.definition else (root / "definition")
    ensure_exists(definition, "dir")

    cmd = [
        "kevm",
        "prove",
        str(spec_k),
        "--definition",
        str(definition),
        "--spec-module",
        args.spec_module,
        "--use-booster",
        "--workers",
        "1",
        "--verbose"
    ]

    if args.extra:
        cmd.extend(args.extra)

    res = run_cmd(cmd, cwd=root, check=False)
    return res.returncode


def _render_layout_python(entries: list) -> str:
    supported = [(label, d) for label, d, _ in entries if d is not None]
    pad = max((len(label) for label, _ in supported), default=0) if supported else 0

    lines = ['"layout": {']
    for label, d, comment in entries:
        if d is None:
            lines.append(f"    {comment}")
            continue
        key_part = f'"key": "{d["key"]}", ' if "key" in d else ""
        line = f'    "{label}":{" " * (pad - len(label) + 4)}{{"slot": {d["slot"]}, {key_part}"value": "{d["value"]}"}},'
        lines.append(line)
    lines.append("},")
    return "\n".join(lines)


def _render_layout_json(entries: list) -> str:
    result = {}
    for label, d, _ in entries:
        if d is not None:
            result[label] = d
    return json.dumps(result, indent=2)


def cmd_import_layout(args: argparse.Namespace) -> int:
    sol_path = Path(args.contract).resolve()
    ensure_exists(sol_path, "file")

    cmd = ["solc", "--combined-json", "storage-layout", str(sol_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    data = json.loads(proc.stdout)
    contracts = data["contracts"]

    if args.name:
        key = next((k for k in contracts if k.endswith(":" + args.name)), None)
        if key is None:
            available = [k.split(":", 1)[1] for k in contracts]
            raise SystemExit(
                f"Contract {args.name!r} not found in {sol_path.name}. "
                f"Available: {available}"
            )
    else:
        if len(contracts) != 1:
            names = [k.split(":", 1)[1] for k in contracts]
            raise SystemExit(
                f"Multiple contracts in {sol_path.name}: {names}. "
                f"Pass --name to select one."
            )
        key = next(iter(contracts))

    layout_section = contracts[key]["storage-layout"]
    storage = layout_section["storage"]
    types = layout_section["types"]

    entries: list = []
    for s in storage:
        label = s["label"]
        slot = int(s["slot"])
        offset = int(s.get("offset", 0))
        tname = s["type"]
        tinfo = types[tname]
        enc = tinfo.get("encoding")

        if offset != 0:
            entries.append((label, None,
                f"# {label}: packed at slot {slot} offset {offset} — not supported"))
            continue

        if enc == "inplace" and "members" not in tinfo:
            entries.append((label, {"slot": slot, "value": tinfo["label"]}, None))
        elif enc == "mapping":
            kt = types[tinfo["key"]]["label"]
            vt = types[tinfo["value"]]["label"]
            entries.append((label, {"slot": slot, "key": kt, "value": vt}, None))
        else:
            entries.append((label, None,
                f"# {label}: unsupported encoding={enc} type={tinfo.get('label', tname)}"))

    fmt = args.format
    text = _render_layout_python(entries) if fmt == "python" else _render_layout_json(entries)

    if args.out:
        out = Path(args.out).resolve()
        out.write_text(text + "\n", encoding="utf-8")
        print(f"Wrote layout to {out}")
    else:
        print(text)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="bprover")
    sub = p.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a project")
    p_init.add_argument("path", nargs="?", default=".")
    p_init.set_defaults(func=cmd_init)

    p_new = sub.add_parser("new-spec", help="Create minimal DSL .py spec skeleton")
    p_new.add_argument("name", help="Spec name without extension")
    p_new.add_argument("--out", help="Output path for the .py spec")
    p_new.add_argument("--module", help="Module name inside the generated spec")
    p_new.set_defaults(func=cmd_new_spec)

    p_emit = sub.add_parser("emit", help="Emit K spec from DSL .py/.json/.yaml")
    p_emit.add_argument("--spec", required=True, help="Input spec path")
    p_emit.add_argument("--out", help="Output .k path")
    p_emit.set_defaults(func=cmd_emit)

    p_compile = sub.add_parser("compile", help="Rebuild a KEVM definition from a .k specification")
    p_compile.add_argument(
        "--spec",
        default="specs/verification.k",
        help="Path to the .k file to compile (default: specs/verification.k)",
    )
    p_compile.add_argument(
        "--definition",
        help="Output definition directory (default: definition)",
    )
    p_compile.add_argument(
        "--main-module",
        default="VERIFICATION",
        help="Main module for kevm kompile-spec (default: VERIFICATION)",
    )
    p_compile.add_argument(
        "extra",
        nargs=argparse.REMAINDER,
        help="Extra arguments passed through to kevm kompile-spec",
    )
    p_compile.set_defaults(func=cmd_compile)

    p_prove = sub.add_parser("prove", help="Run kevm prove on a .k spec")
    p_prove.add_argument("--spec", required=True, help="Path to .k spec")
    p_prove.add_argument("--definition", help="Path to compiled definition (default: definition)")
    p_prove.add_argument("--spec-module", default="ERC20-TRANSFER-SPEC")
    p_prove.add_argument("extra", nargs=argparse.REMAINDER)
    p_prove.set_defaults(func=cmd_prove)

    p_imp = sub.add_parser(
        "import-layout",
        help="Generate a DSL `layout` block from a Solidity contract via solc",
    )
    p_imp.add_argument("contract", help="Path to .sol file")
    p_imp.add_argument("--name", help="Contract name (required if .sol defines >1 contract)")
    p_imp.add_argument("--out", help="Write output to file instead of stdout")
    p_imp.add_argument(
        "--format", choices=["python", "json"], default="python",
        help="Output format: python dict literal (default) or JSON",
    )
    p_imp.set_defaults(func=cmd_import_layout)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
