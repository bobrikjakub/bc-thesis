from __future__ import annotations
import os, json
from typing import Any, Dict, List, Tuple

IND = "  "

HEADER_REQS = (
    'requires "evm.md"\n'
    'requires "abi.md"\n'
    'requires "buf.md"\n'
    'requires "serialization.md"\n\n'
)

def k_cell(tag: str, content: str, ind: int = 0) -> str:
    return f"{IND*ind}<{tag}> {content} </{tag}>\n"

def k_require_clauses(reqs: List[str]) -> str:
    return (f"{IND}requires " + " andBool ".join(reqs) + "\n") if reqs else ""

def evmc_status(code: str) -> str:
    c = code.lower()
    if c == "success": return "EVMC_SUCCESS"
    if c == "revert":  return "EVMC_REVERT"
    return code

def abi_arg_typed(spec: str) -> str:
    name, typ = [x.strip() for x in spec.split(":", 1)]
    t = typ.lower()
    if t == "uint256": return f"#uint256({name})"
    if t == "address": return f"#address({name})"
    raise ValueError(f"Unsupported ABI type: {typ}")

def abi_calldata(signature: str, args: List[str]) -> str:
    fname = signature.split("(", 1)[0].strip()
    typed = ", ".join(abi_arg_typed(a) for a in args) if args else ".TypedArgs"
    return f'#abiCallData("{fname}", {typed})'

def keccak_slot_expr(key_vars: List[str], slot: int) -> str:
    expr: str = str(slot)
    for k in key_vars:
        expr = f"keccak(#buf(32, {k}) +Bytes #buf(32, {expr}))"
    return expr

def render_storage(
    pre: Dict[str, str],
    post: Dict[str, str],
    rest_name: str = "REST",
) -> str:
    keys = list({*pre.keys(), *post.keys()})
    if not keys:
        return f"{IND*4}<storage> _ </storage>\n"
    keys.sort()
    lines: List[str] = []
    lines.append(f"{IND*4}<storage>")
    for k in keys:
        lines.append(f"{IND*5}({k} |-> {pre.get(k, '_')})")
    lines.append(f"{IND*5}{rest_name}:Map")
    lines.append(f"{IND*4}=>")
    for k in keys:
        lines.append(f"{IND*5}({k} |-> {post.get(k, '?_')})")
    lines.append(f"{IND*5}{rest_name}")
    lines.append(f"{IND*4}</storage>\n")
    return "\n".join(lines)

def auto_requires(symbol_sorts: Dict[str, str], used: List[str]) -> List[str]:
    reqs: List[str] = []
    for s in used:
        sort = symbol_sorts.get(s, "")
        if sort == "address":
            reqs.append(f"#rangeAddress({s})")
        elif sort == "uint256":
            reqs.append(f"#rangeUInt(256, {s})")
    return reqs

def storage_uniqueness_constraints(
    storage_keys: List[str],
    rest_name: str = "REST",
) -> List[str]:
    symbolic = [k for k in storage_keys if not k.isdigit()]
    constraints: List[str] = []
    for k in symbolic:
        constraints.append(f"notBool ({k} in_keys({rest_name}))")
    for i, k1 in enumerate(symbolic):
        for k2 in symbolic[i + 1:]:
            constraints.append(f"{k1} =/=Int {k2}")
    return constraints

def load_code_hex(art: Dict[str, Any]) -> Tuple[str, bool]:
    if not art:
        return ..., False

    if "code_hex" in art:
        code = (art.get("code_hex") or "").strip()
        if code.startswith("0x"): code = code[2:]
        if code:
            return code, True
        else:
            print("Warning: 'code_hex' field present but empty")
            return "...", False

    if "bin_runtime_file" in art:
        path = art["bin_runtime_file"]
        if not os.path.exists(path):
            print(f"Warning: bin_runtime_file not found: {path}")
            return "...", False
        try:
            with open(path, "r") as f:
                code = (f.read() or "").strip()
            if not code:
                print(f"Warning: bin_runtime_file is empty: {path}")
                return "...", False
            if code.startswith("0x"): code = code[2:]
            return code, True
        except Exception as e:
            print(f"Warning: Failed to read bin_runtime_file: {path}\n  Error: {e}")
            return "...", False

    if "artifact_json" in art:
        path = art["artifact_json"]
        if not os.path.exists(path):
            print(f"Warning: artifact_json not found: {path}")
            return "...", False
        try:
            with open(path, "r") as f:
                data = json.load(f)
            code = data.get("deployedBytecode") or data.get("bytecode") or ""
            if isinstance(code, dict):
                code = code.get("object", "")
            code = (code or "").strip()
            if not code:
                print(f"Warning: No bytecode found in artifact_json: {path}")
                return "...", False
            if code.startswith("0x"): code = code[2:]
            return code, True
        except json.JSONDecodeError as e:
            print(f"Warning: Invalid JSON in artifact_json: {path}\n  Error: {e}")
            return "...", False
        except Exception as e:
            print(f"Warning: Failed to read artifact_json: {path}\n  Error: {e}")
            return "...", False

    return "...", False

def normalize_storage_map(
    raw: Dict[str, str], layout: Dict[str, Any]
) -> Tuple[Dict[str, str], List[str]]:
    
    out: Dict[str, str] = {}
    constraints: List[str] = []

    for key, val in (raw or {}).items():
        k = key.strip().replace(" ", "")

        if "[" not in k:
            if k.isdigit():
                out[k] = val
                continue
            entry = layout.get(k, {})
            if entry and "slot" in entry and "key" not in entry:
                out[str(entry["slot"])] = val
            else:
                storage_key = k if k.startswith("K_") else f"K_{k.upper()}"
                out[storage_key] = val
            continue

        name, idx = k.split("[", 1)
        assert idx.endswith("]"), f"Bad storage key syntax: {key}"
        inner = idx[:-1]
        index_vars = [v.strip() for v in inner.split(",")] if inner else []
        upper_name = name.upper()
        if len(index_vars) == 1:
            storage_key = f"K_{upper_name}_{index_vars[0]}"
        else:
            storage_key = "K_" + "_".join([upper_name] + index_vars)
        out[storage_key] = val

        entry = layout.get(name, {})
        if entry and "slot" in entry:
            keccak_expr = keccak_slot_expr(index_vars, entry["slot"])
            constraints.append(f"{storage_key} ==Int {keccak_expr}")

    return out, constraints

def emit_single_call_claim(
    cl: Dict[str, Any],
    code_hex: str,
    code_loaded: bool,
    symbol_sorts: Dict[str, str],
    pin_entry_default: bool = False,
    default_gas: int = 3000000,
    default_callgas: int = 3000000,
    use_gas_default: bool = True,
) -> Tuple[str, List[str]]:
    name = cl.get("name", "")

    pre_storage_raw  = cl.get("pre", {}).get("storage", {}) or {}
    post_storage_raw = cl.get("post", {}).get("storage", {}) or {}
    layout           = cl.get("layout", {})

    pre_storage,  pre_keccak  = normalize_storage_map(pre_storage_raw,  layout)
    post_storage, post_keccak = normalize_storage_map(post_storage_raw, layout)
    keccak_constraints = list(dict.fromkeys(pre_keccak + post_keccak))

    call = cl["call"]
    to      = call["to"]
    sender  = call["from"]
    value   = call.get("value", 0)
    sig     = call["fn"]
    args    = call.get("args", [])
    status  = evmc_status(cl.get("post", {}).get("status", "success"))

    all_storage_keys = list({*pre_storage.keys(), *post_storage.keys()})
    uniqueness_constraints = storage_uniqueness_constraints(all_storage_keys)

    reqs: List[str] = []
    reqs += auto_requires(symbol_sorts, [to, sender])
    for a in args:
        var = a.split(":", 1)[0].strip()
        reqs += auto_requires(symbol_sorts, [var])
    reqs += keccak_constraints
    reqs += uniqueness_constraints
    reqs += cl.get("requires", [])

    ret = cl.get("post", {}).get("returns")
    returns_txt = ""
    output_term = cl.get("post", {}).get("output_term")
    if output_term is not None:
        returns_txt = k_cell("output", f"_ => {output_term}", 5)
    elif ret:
        typ = ret["type"].lower()
        val = ret["value"]
        if typ == "uint256":
            returns_txt = k_cell("output", f"_ => #buf(32, {val})", 5)
        else:
            raise ValueError(f"Unsupported return type: {ret['type']}")

    calldata = abi_calldata(sig, args)

    program_is_placeholder = (code_hex == "...")
    program_cell_value = f'#parseByteStack("{code_hex}")' if not program_is_placeholder else '#parseByteStack("...")'

    pin_entry = cl.get("pin_entry", pin_entry_default)
    use_gas = bool(cl.get("useGas", use_gas_default))
    pin_now = pin_entry and code_loaded and not program_is_placeholder
    extra_accounts = [acct for acct in cl.get("extra_accounts", []) if acct not in {to, sender}]

    gas_val = int(cl.get("gas", default_gas))
    callgas_val = int(cl.get("callGas", default_callgas))

    body: List[str] = []
    body.append(f"{IND}claim\n")
    body.append(f"{IND*2}<kevm>\n")
    body.append(f"{IND*3}<k> #execute => #halt </k>\n")
    body.append(f"{IND*3}<exit-code> _ </exit-code>\n")
    body.append(f"{IND*3}<mode> NORMAL </mode>\n")
    body.append(f"{IND*3}<schedule> SHANGHAI </schedule>\n")
    body.append(f"{IND*3}<useGas> {'true' if use_gas else 'false'} </useGas>\n")
    body.append(f"{IND*3}<ethereum>\n")
    body.append(f"{IND*4}<evm>\n")
    body.append(k_cell("statusCode", f"_ => {status}", 5))
    if returns_txt:
        body.append(returns_txt)
    body.append(f"{IND*5}<callState>\n")
    body.append(k_cell("id",       f"{to}:Int", 6))
    body.append(k_cell("caller",   f"{sender}:Int", 6))
    body.append(k_cell("callValue",str(value), 6))
    body.append(k_cell("callData", calldata, 6))
    body.append(k_cell("codeAddr", to, 6))
    body.append(k_cell("program",  program_cell_value, 6))
    if pin_now:
        body.append(k_cell("pc", "0 => ?_", 6))
        body.append(k_cell("wordStack", ".WordStack => ?_", 6))
        body.append(k_cell("localMem", 'b"" => ?_', 6))
        body.append(k_cell("memoryUsed", "0 => ?_", 6))
        body.append(k_cell("static", "false => ?_", 6))
        body.append(k_cell("callDepth", "0 => ?_", 6))
        body.append(k_cell("gas", f"{gas_val} => ?_", 6))
        body.append(k_cell("callGas", f"{callgas_val} => ?_", 6))
        if code_hex != "...":
            jd = f'#computeValidJumpDests(#parseByteStack("{code_hex}")) => ?_'
        else:
            jd = "_ => ?_"
        body.append(k_cell("jumpDests", jd, 6))
    body.append(f"{IND*6}...\n")
    body.append(f"{IND*5}</callState>\n")
    body.append(f"{IND*5}...\n")
    body.append(f"{IND*4}</evm>\n")
    body.append(f"{IND*4}<network>\n")
    body.append(f"{IND*5}<accounts>\n")

    body.append(f"{IND*6}<account>\n")
    body.append(k_cell("acctID", to, 7))
    body.append(k_cell("balance", "_", 7))
    body.append(k_cell("code", program_cell_value, 7))
    body.append(render_storage(pre_storage, post_storage))
    body.append(k_cell("origStorage", "_", 7))
    body.append(k_cell("transientStorage", "_", 7))
    body.append(k_cell("nonce", "_", 7))
    body.append(f"{IND*6}</account>\n")

    body.append(f"{IND*6}<account>\n")
    body.append(k_cell("acctID", sender, 7))
    body.append(k_cell("balance", "_", 7))
    body.append(k_cell("code", "_", 7))
    body.append(k_cell("storage", "_", 7))
    body.append(k_cell("origStorage", "_", 7))
    body.append(k_cell("transientStorage", "_", 7))
    body.append(k_cell("nonce", "_", 7))
    body.append(f"{IND*6}</account>\n")

    for acct in extra_accounts:
        body.append(f"{IND*6}<account>\n")
        body.append(k_cell("acctID", acct, 7))
        body.append(k_cell("balance", "_", 7))
        body.append(k_cell("code", "_", 7))
        body.append(k_cell("storage", "_", 7))
        body.append(k_cell("origStorage", "_", 7))
        body.append(k_cell("transientStorage", "_", 7))
        body.append(k_cell("nonce", "_", 7))
        body.append(f"{IND*6}</account>\n")

    body.append(f"{IND*6}...\n")
    body.append(f"{IND*5}</accounts>\n")
    body.append(f"{IND*5}...\n")
    body.append(f"{IND*4}</network>\n")
    body.append(f"{IND*3}</ethereum>\n")
    body.append(f"{IND*2}</kevm>\n")
    return ("".join(body), reqs)


def emit_multicontract_claim(
    cl: Dict[str, Any],
    contracts_config: Dict[str, Any],
    symbol_sorts: Dict[str, str],
    pin_entry_default: bool = False,
    default_gas: int = 3000000,
    default_callgas: int = 3000000,
    use_gas_default: bool = True,
) -> Tuple[str, List[str]]:

    call    = cl["call"]
    to      = call["to"]
    sender  = call["from"]
    value   = call.get("value", 0)
    sig     = call["fn"]
    args    = call.get("args", [])
    status  = evmc_status(cl.get("post", {}).get("status", "success"))

    pre_accounts  = cl.get("pre",  {}).get("accounts", {})
    post_accounts = cl.get("post", {}).get("accounts", {})

    callee_cfg        = contracts_config.get(to, {})
    callee_code_hex   = callee_cfg.get("code_hex", "...")
    callee_code_loaded = callee_cfg.get("code_loaded", False)
    program_cell_value = f'#parseByteStack("{callee_code_hex}")'

    pin_entry = cl.get("pin_entry", pin_entry_default)
    use_gas   = bool(cl.get("useGas", use_gas_default))
    pin_now   = pin_entry and callee_code_loaded and callee_code_hex != "..."
    gas_val     = int(cl.get("gas",     default_gas))
    callgas_val = int(cl.get("callGas", default_callgas))

    calldata = abi_calldata(sig, args)

    reqs: List[str] = []
    reqs += auto_requires(symbol_sorts, [to, sender])
    for a in args:
        var = a.split(":", 1)[0].strip()
        reqs += auto_requires(symbol_sorts, [var])

    all_keccak: List[str] = []
    all_uniqueness: List[str] = []
    contract_storages: Dict[str, Tuple[Dict[str, str], Dict[str, str]]] = {}

    for name, cfg in contracts_config.items():
        layout   = cfg.get("layout", {})
        pre_raw  = pre_accounts.get(name,  {}).get("storage", {})
        post_raw = post_accounts.get(name, {}).get("storage", {})
        pre_norm,  pre_keccak  = normalize_storage_map(pre_raw,  layout)
        post_norm, post_keccak = normalize_storage_map(post_raw, layout)
        keccak = list(dict.fromkeys(pre_keccak + post_keccak))
        all_keccak.extend(keccak)

        rest_name = f"REST_{name}"
        all_storage_keys = list({*pre_norm.keys(), *post_norm.keys()})
        all_uniqueness.extend(storage_uniqueness_constraints(all_storage_keys, rest_name))

        contract_storages[name] = (pre_norm, post_norm)

    reqs += list(dict.fromkeys(all_keccak))
    reqs += all_uniqueness
    reqs += cl.get("requires", [])

    ret = cl.get("post", {}).get("returns")
    returns_txt = ""
    output_term = cl.get("post", {}).get("output_term")
    if output_term is not None:
        returns_txt = k_cell("output", f"_ => {output_term}", 5)
    elif ret:
        typ = ret["type"].lower()
        val = ret["value"]
        if typ == "uint256":
            returns_txt = k_cell("output", f"_ => #buf(32, {val})", 5)
        else:
            raise ValueError(f"Unsupported return type: {ret['type']}")

    body: List[str] = []
    body.append(f"{IND}claim\n")
    body.append(f"{IND*2}<kevm>\n")
    body.append(f"{IND*3}<k> #execute => #halt </k>\n")
    body.append(f"{IND*3}<exit-code> _ </exit-code>\n")
    body.append(f"{IND*3}<mode> NORMAL </mode>\n")
    body.append(f"{IND*3}<schedule> SHANGHAI </schedule>\n")
    body.append(f"{IND*3}<useGas> {'true' if use_gas else 'false'} </useGas>\n")
    body.append(f"{IND*3}<ethereum>\n")
    body.append(f"{IND*4}<evm>\n")
    body.append(k_cell("statusCode", f"_ => {status}", 5))
    if returns_txt:
        body.append(returns_txt)
    body.append(f"{IND*5}<callState>\n")
    body.append(k_cell("id",        f"{to}:Int",     6))
    body.append(k_cell("caller",    f"{sender}:Int", 6))
    body.append(k_cell("callValue", str(value),      6))
    body.append(k_cell("callData",  calldata,        6))
    body.append(k_cell("codeAddr",  to,              6))
    body.append(k_cell("program",   program_cell_value, 6))
    if pin_now:
        body.append(k_cell("pc", "0 => ?_", 6))
        body.append(k_cell("wordStack", ".WordStack => ?_", 6))
        body.append(k_cell("localMem", 'b"" => ?_', 6))
        body.append(k_cell("memoryUsed", "0 => ?_", 6))
        body.append(k_cell("static", "false => ?_", 6))
        body.append(k_cell("callDepth", "0 => ?_", 6))
        body.append(k_cell("gas", f"{gas_val} => ?_", 6))
        body.append(k_cell("callGas", f"{callgas_val} => ?_", 6))
        if callee_code_hex != "...":
            jd = f'#computeValidJumpDests(#parseByteStack("{callee_code_hex}")) => ?_'
        else:
            jd = "_ => ?_"
        body.append(k_cell("jumpDests", jd, 6))
    body.append(f"{IND*6}...\n")
    body.append(f"{IND*5}</callState>\n")
    body.append(f"{IND*5}...\n")
    body.append(f"{IND*4}</evm>\n")
    body.append(f"{IND*4}<network>\n")
    body.append(f"{IND*5}<accounts>\n")

    for name, cfg in contracts_config.items():
        code_hex  = cfg.get("code_hex", "...")
        code_cell = f'#parseByteStack("{code_hex}")'
        pre_storage, post_storage = contract_storages[name]
        rest_name   = f"REST_{name}"
        balance_val = str(pre_accounts.get(name, {}).get("balance", 0))
        body.append(f"{IND*6}<account>\n")
        body.append(k_cell("acctID",           name,        7))
        body.append(k_cell("balance",          balance_val, 7))
        body.append(k_cell("code",             code_cell,   7))
        body.append(render_storage(pre_storage, post_storage, rest_name=rest_name))
        body.append(k_cell("origStorage",      "_",         7))
        body.append(k_cell("transientStorage", "_",         7))
        body.append(k_cell("nonce",            "_",         7))
        body.append(f"{IND*6}</account>\n")

    if sender not in contracts_config:
        sender_balance = str(pre_accounts.get(sender, {}).get("balance", 0))
        body.append(f"{IND*6}<account>\n")
        body.append(k_cell("acctID",           sender,         7))
        body.append(k_cell("balance",          sender_balance, 7))
        body.append(k_cell("code",             "_",            7))
        body.append(k_cell("storage",          "_",            7))
        body.append(k_cell("origStorage",      "_",            7))
        body.append(k_cell("transientStorage", "_",            7))
        body.append(k_cell("nonce",            "_",            7))
        body.append(f"{IND*6}</account>\n")

    body.append(f"{IND*6}...\n")
    body.append(f"{IND*5}</accounts>\n")
    body.append(f"{IND*5}...\n")
    body.append(f"{IND*4}</network>\n")
    body.append(f"{IND*3}</ethereum>\n")
    body.append(f"{IND*2}</kevm>\n")
    return ("".join(body), reqs)


def emit_module(mod: str, imports: List[str], claims: List[Tuple[str, List[str]]]) -> str:
    out: List[str] = []
    out += [HEADER_REQS, f"module {mod}\n"]
    for imp in (imports or ["VERIFICATION"]):
        out.append(f"{IND}imports {imp}\n")
    out.append("\n")
    for txt, reqs in claims:
        out.append(txt)
        out.append(k_require_clauses(reqs))
        out.append("\n")
    out.append("endmodule\n")
    return "".join(out)


def compile_yaml_to_k(data: Dict[str, Any]) -> str:
    module  = data["module"]
    imports = data.get("imports", ["VERIFICATION"])
    symbols = data.get("symbols", {})
    symbol_sorts = symbols

    pin_entry_default = bool(data.get("pin_entry", False))
    default_gas       = int(data.get("gas", 3000000))
    default_callgas   = int(data.get("callGas", default_gas))
    use_gas_default   = bool(data.get("useGas", True))

    if "contracts" in data:
        contracts_raw = data["contracts"]
        contracts_config: Dict[str, Any] = {}
        for name, cfg in contracts_raw.items():
            art = cfg.get("artifact", {})
            if art:
                code_hex, code_loaded = load_code_hex(art)
                if not code_loaded:
                    print(f"ℹ Contract '{name}' will use placeholder bytecode ('...')")
            else:
                code_hex, code_loaded = "...", False
            contracts_config[name] = {
                "code_hex":    code_hex,
                "code_loaded": code_loaded,
                "layout":      cfg.get("layout", {}),
            }

        claims_out: List[Tuple[str, List[str]]] = []
        for cl in data["claims"]:
            txt, reqs = emit_multicontract_claim(
                cl, contracts_config, symbol_sorts,
                pin_entry_default=pin_entry_default,
                default_gas=default_gas,
                default_callgas=default_callgas,
                use_gas_default=use_gas_default,
            )
            claims_out.append((txt, reqs))

        return emit_module(module, imports, claims_out)

    art = data.get("artifact", {})
    use_real_code = bool(data.get("use_real_code", True)) if art else False

    if use_real_code and art:
        code_hex, code_loaded = load_code_hex(art)
        if not code_loaded:
            print(f"ℹ Spec '{module}' will use placeholder bytecode ('...')")
    else:
        code_hex, code_loaded = "...", False

    claims_out_single: List[Tuple[str, List[str]]] = []
    for cl in data["claims"]:
        cl = {**cl, "layout": data.get("layout", {})}
        txt, reqs = emit_single_call_claim(
            cl, code_hex, code_loaded, symbol_sorts,
            pin_entry_default=pin_entry_default,
            default_gas=default_gas,
            default_callgas=default_callgas,
            use_gas_default=use_gas_default,
        )
        claims_out_single.append((txt, reqs))

    return emit_module(module, imports, claims_out_single)
