spec = {
    "module": "SIMPLE-BANK-WITHDRAW-SPEC",

    "imports": ["VERIFICATION"],

    "artifact": {
        "bin_runtime_file": "specs/build/SimpleBank.bin-runtime"
    },

    "symbols": {
        "BANK": "address",
        "USER": "address",
        "AMT":  "uint256",
        "B":    "uint256",
        "TD":   "uint256" 
    },

    "layout": {
        "balances": { "slot": 0, "key": "address", "value": "uint256" },
        "totalDeposits": { "slot": 1, "value": "uint256" }
    },

    "claims": [
        {
            "name": "withdraw_updates_balances_and_total",
            "pre": {
                "storage": {
                    "balances[USER]": "B",
                    "totalDeposits":  "TD"
                }
            },
            "call": {
                "from":  "USER",
                "to":    "BANK",
                "value": 0,
                "fn":    "withdraw(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "balances[USER]": "B -Int AMT",
                    "totalDeposits":  "TD -Int AMT"
                }
            },
            "requires": [
                "AMT <=Int B",
                "AMT >Int 0"
            ]
        },

        {
            "name": "withdraw_insufficient_reverts",
            "pre": {
                "storage": {
                    "balances[USER]": "B",
                    "totalDeposits":  "TD"
                }
            },
            "call": {
                "from":  "USER",
                "to":    "BANK",
                "value": 0,
                "fn":    "withdraw(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "balances[USER]": "B",
                    "totalDeposits":  "TD"
                }
            },
            "requires": [
                "AMT >Int B",
                "AMT >Int 0"
            ]
        }
    ]
}