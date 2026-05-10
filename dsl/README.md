# bprover User Manual

`bprover` is a small command-line tool for writing smart-contract verification tasks in a compact Python/JSON/YAML DSL and translating them into K specifications that can be compiled and proved with KEVM.

This repository contains:

- the `bprover` Python CLI,
- the DSL-to-K emitter,
- example Solidity contracts,
- example DSL specifications,
- generated K specifications,
- compiled runtime bytecode artifacts used by the examples.

The project is suitable both as a teaching prototype and as a practical workflow for expressing reachability-style verification claims over EVM smart contracts.

## 1. What The Tool Does

The intended workflow is:

1. Write a specification in the DSL (`.py`, `.json`, or `.yml`).
2. Run `bprover emit` to generate a `.k` file.
3. Run `bprover compile` to build a KEVM definition from a verification module.
4. Run `bprover prove` to discharge claims against the compiled definition.

In short:

- the DSL is the user-friendly input format,
- the `.k` file is the executable verification specification,
- KEVM performs compilation and symbolic proof search.

## 2. Repository Overview

Main directories in this repository:

- `bprover/` - Python package implementing the CLI.
- `scripts/` - helper scripts used by the CLI, mainly DSL parsing and emission.
- `contracts/` - example Solidity contracts used for experiments.
- `specs/` - authored DSL specs, generated K specs, and several example proof targets.
- `specs/build/` - runtime bytecode artifacts used by example specs.
- `definition/` - compiled KEVM definition output.
- `build/` - additional compiled artifacts.
- `out/` - reserved output directory.

Important files:

- [pyproject.toml](/Users/jakubbobrik/Desktop/FIIT/bc/dsl/dslko/pyproject.toml) defines the Python package and registers the `bprover` entry point.
- [bprover/cli.py](/Users/jakubbobrik/Desktop/FIIT/bc/dsl/dslko/bprover/cli.py) defines the user-facing commands.
- [scripts/compile_spec.py](/Users/jakubbobrik/Desktop/FIIT/bc/dsl/dslko/scripts/compile_spec.py) loads DSL specs from Python, JSON, or YAML.
- [scripts/dsl_emit.py](/Users/jakubbobrik/Desktop/FIIT/bc/dsl/dslko/scripts/dsl_emit.py) converts the DSL representation into K claims.
- [specs/verification.k](/Users/jakubbobrik/Desktop/FIIT/bc/dsl/dslko/specs/verification.k) is the base verification module used during KEVM compilation.

## 3. Prerequisites

### Required

- Python `3.10` or newer
- `pip`
- KEVM installed and available on `PATH` as `kevm`

The package metadata in [pyproject.toml](/Users/jakubbobrik/Desktop/FIIT/bc/dsl/dslko/pyproject.toml) requires Python `>=3.10`.

### Conditionally Required

- `PyYAML` if you want to use YAML specs (`.yml` or `.yaml`)
- Solidity compiler tooling if you want to regenerate runtime bytecode artifacts from `.sol` files

### Practical Notes

- The `emit` command works entirely in Python and can run without KEVM.
- The `compile` and `prove` commands require a working KEVM installation.
- The examples rely on runtime bytecode files such as `specs/build/Token.bin-runtime` and `specs/build/BuggyToken.bin-runtime`.

## 4. Installation

### 4.1. Create and activate a virtual environment

From the repository root:

```bash
cd dslko
python3 -m venv .venv
source .venv/bin/activate
```

### 4.2. Install the package

```bash
pip install -e .
```

This installs the `bprover` command in editable mode.

### 4.3. Optional YAML support

```bash
pip install pyyaml
```

Without `PyYAML`, YAML specs will fail with a clear error message from `scripts/compile_spec.py`.

### 4.4. Verify the installation

```bash
bprover --help
```

Expected commands:

- `init`
- `new-spec`
- `new-spec-test`
- `emit`
- `compile`
- `prove`
