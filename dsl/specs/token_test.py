spec = {
    "module": "TOKEN-ONLY-OWNER-MINT-SPEC",
    "imports": ["VERIFICATION"],
    "artifact": {
        "bin_runtime_file": "specs/build/Token.bin-runtime",
    },
    "symbols": {
        "TOKEN": "address",
        "FROM": "address",
        "TO": "address",
        "OWNER": "address",
        "AMT": "uint256",
    },
    "pin_entry": True,
    "useGas": False,
    "claims": [
        {
            "name": "mint_by_non_owner_reverts",
            "pre": {
                "storage": {
                    "0": "OWNER:Int",
                }
            },
            "call": {
                "from": "FROM",
                "to": "TOKEN",
                "value": 0,
                "fn": "mint(address,uint256)",
                "args": ["TO:address", "AMT:uint256"],
            },
            "post": {
                "status": "revert",
                "output_term": "?_",
                "storage": {
                    "0": "OWNER:Int",
                },
            },
            "extra_accounts": ["TO"],
            "requires": [
                "#rangeAddress(OWNER)",
                "AMT >Int 0",
                "FROM =/=Int OWNER",
                "FROM =/=Int TOKEN",
                "TO =/=Int 0",
                "TO =/=Int TOKEN",
            ],
        }
    ],
}
