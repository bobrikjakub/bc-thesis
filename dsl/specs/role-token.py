spec = {
    "module":  "ROLE-TOKEN-SPEC",
    "imports": ["VERIFICATION"],

    "artifact": {
        "bin_runtime_file": "specs/build/RoleToken.bin-runtime"
    },

    "symbols": {
        "CONTRACT":   "address",
        "ADMIN":      "address",
        "MINTER":     "address",
        "NEW_MINTER": "address",
        "ATTACKER":   "address",
        "SENDER":     "address",
        "TO":         "address",
        "AMT":        "uint256",
        "BAL_TO":     "uint256",
        "BAL_SENDER": "uint256",
        "TS":         "uint256",
    },

    "layout": {
        "balances":    {"slot": 0, "key": "address", "value": "uint256"},
        "totalSupply": {"slot": 1, "value": "uint256"},
        "admin":       {"slot": 2, "value": "address"},
        "minter":      {"slot": 3, "value": "address"},
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "mint_minter_success",
            "pre": {
                "storage": {
                    "balances[TO]": "BAL_TO",
                    "totalSupply":  "TS",
                    "minter":       "MINTER",
                }
            },
            "call": {
                "from":  "MINTER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "mint(address,uint256)",
                "args":  ["TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "balances[TO]": "BAL_TO +Int AMT",
                    "totalSupply":  "TS +Int AMT",
                    "minter":       "MINTER",
                }
            },
            "requires": [
                "#rangeAddress(MINTER)",
                "#rangeUInt(256, BAL_TO)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "BAL_TO +Int AMT <Int pow256",
                "TS +Int AMT <Int pow256",
            ]
        },

        {
            "name": "mint_nonminter_reverts",
            "pre": {
                "storage": {
                    "minter": "MINTER",
                }
            },
            "call": {
                "from":  "ATTACKER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "mint(address,uint256)",
                "args":  ["TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "minter": "MINTER",
                }
            },
            "requires": [
                "#rangeAddress(MINTER)",
                "ATTACKER =/=Int MINTER",
            ]
        },

        {
            "name": "setMinter_admin_success",
            "pre": {
                "storage": {
                    "admin":  "ADMIN",
                    "minter": "MINTER",
                }
            },
            "call": {
                "from":  "ADMIN",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "setMinter(address)",
                "args":  ["NEW_MINTER:address"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "admin":  "ADMIN",
                    "minter": "NEW_MINTER",
                }
            },
            "requires": [
                "#rangeAddress(ADMIN)",
                "#rangeAddress(MINTER)",
            ]
        },

        {
            "name": "setMinter_nonadmin_reverts",
            "pre": {
                "storage": {
                    "admin": "ADMIN",
                }
            },
            "call": {
                "from":  "ATTACKER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "setMinter(address)",
                "args":  ["NEW_MINTER:address"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "admin": "ADMIN",
                }
            },
            "requires": [
                "#rangeAddress(ADMIN)",
                "ATTACKER =/=Int ADMIN",
            ]
        },

        {
            "name": "transfer_success",
            "pre": {
                "storage": {
                    "balances[SENDER]": "BAL_SENDER",
                    "balances[TO]":     "BAL_TO",
                }
            },
            "call": {
                "from":  "SENDER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "transfer(address,uint256)",
                "args":  ["TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "balances[SENDER]": "BAL_SENDER -Int AMT",
                    "balances[TO]":     "BAL_TO +Int AMT",
                }
            },
            "requires": [
                "#rangeUInt(256, BAL_SENDER)",
                "#rangeUInt(256, BAL_TO)",
                "AMT >Int 0",
                "AMT <=Int BAL_SENDER",
                "BAL_TO +Int AMT <Int pow256",
                "SENDER =/=Int TO",
            ]
        },

        {
            "name": "transfer_insufficient_reverts",
            "pre": {
                "storage": {
                    "balances[SENDER]": "BAL_SENDER",
                }
            },
            "call": {
                "from":  "SENDER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "transfer(address,uint256)",
                "args":  ["TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "balances[SENDER]": "BAL_SENDER",
                }
            },
            "requires": [
                "#rangeUInt(256, BAL_SENDER)",
                "AMT >Int 0",
                "AMT >Int BAL_SENDER",
            ]
        },

    ]
}
