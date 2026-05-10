spec = {
    # K module name — use uppercase with hyphens, e.g. "MY-CONTRACT-SPEC"
    "module": "NEW_SPEC_EXAMPLE",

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
