spec = {
    "module":  "BUGGY-BANK-SPEC",
    "imports": ["VERIFICATION"],

    "artifact": {
        "bin_runtime_file": "specs/build/BuggyBank.bin-runtime"
    },

    "symbols": {
        "BANK": "address",
        "FROM": "address",
        "AMT":  "uint256",
        "BAL":  "uint256",
        "TD":   "uint256",
    },

    "layout": {
        "balances":      {"slot": 0, "key": "address", "value": "uint256"},
        "totalDeposits": {"slot": 1, "value": "uint256"},
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "withdraw_valid_succeeds",

            "pre": {
                "storage": {
                    "balances[FROM]": "BAL",
                    "totalDeposits":  "TD",
                }
            },

            "call": {
                "from":  "FROM",
                "to":    "BANK",
                "value": 0,
                "fn":    "withdraw(uint256)",
                "args":  ["AMT:uint256"],
            },

            "post": {
                "status": "success",
                "storage": {
                    "balances[FROM]": "BAL -Int AMT",
                    "totalDeposits":  "TD  -Int AMT",
                }
            },

            "requires": [
                "#rangeAddress(BANK)",
                "#rangeAddress(FROM)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TD)",
                "AMT >Int 0",
                "AMT <=Int BAL",
                "TD >=Int AMT",
                "BAL <=Int TD",
                "FROM =/=Int BANK",
            ],
        },

        {
            "name": "withdraw_overdraft_must_revert",

            "pre": {
                "storage": {
                    "balances[FROM]": "BAL",
                    "totalDeposits":  "TD",
                }
            },

            "call": {
                "from":  "FROM",
                "to":    "BANK",
                "value": 0,
                "fn":    "withdraw(uint256)",
                "args":  ["AMT:uint256"],
            },

            "post": {
                "status": "revert",
                "storage": {
                    "balances[FROM]": "BAL",
                    "totalDeposits":  "TD",
                }
            },

            "requires": [
                "#rangeAddress(BANK)",
                "#rangeAddress(FROM)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TD)",
                "AMT >Int BAL",
                "TD >=Int BAL",
                "FROM =/=Int BANK",
            ],
        },

    ]
}
