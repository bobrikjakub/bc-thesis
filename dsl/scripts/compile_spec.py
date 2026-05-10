import sys
import json
import importlib.util
from pathlib import Path


def load_spec(path: str):
    path = str(path)

    if path.endswith((".yml", ".yaml")):
        try:
            import yaml
        except ModuleNotFoundError:
            sys.exit("PyYAML missing. Either install it or use .json/.py spec.")
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    if path.endswith(".json"):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    if path.endswith(".py"):
        specobj = importlib.util.spec_from_file_location("userspec", path)
        if specobj is None or specobj.loader is None:
            sys.exit(f"Could not import spec file: {path}")

        mod = importlib.util.module_from_spec(specobj)
        specobj.loader.exec_module(mod)

        if not hasattr(mod, "spec"):
            sys.exit(f"{path} does not define `spec`")

        data = getattr(mod, "spec")
        if callable(data):
            data = data()

        return data

    sys.exit("Unsupported spec format. Use .yml/.yaml, .json or .py")


def _import_compile_yaml_to_k():
    here = Path(__file__).resolve().parent
    dsl_emit_path = here / "dsl_emit.py"

    specobj = importlib.util.spec_from_file_location("dsl_emit_local", str(dsl_emit_path))
    if specobj is None or specobj.loader is None:
        sys.exit(f"Could not load dsl_emit.py from: {dsl_emit_path}")

    mod = importlib.util.module_from_spec(specobj)
    specobj.loader.exec_module(mod)

    if not hasattr(mod, "compile_yaml_to_k"):
        sys.exit(f"{dsl_emit_path} does not export compile_yaml_to_k")

    return mod.compile_yaml_to_k


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 compile_spec.py <spec.(yml|yaml|json|py)> <out.k>")
        sys.exit(1)

    in_path, out_path = sys.argv[1], sys.argv[2]
    data = load_spec(in_path)

    if not isinstance(data, dict):
        sys.exit(
            f"Spec did not evaluate to a dict. Got: {type(data).__name__}\n"
            "For .py specs, define either:\n"
            "  spec = {...}\n"
            "or:\n"
            "  def spec(): return {...}\n"
        )

    compile_yaml_to_k = _import_compile_yaml_to_k()
    k_text = compile_yaml_to_k(data)

    outp = Path(out_path)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(k_text, encoding="utf-8")

    print(f"Wrote {outp}")


if __name__ == "__main__":
    main()