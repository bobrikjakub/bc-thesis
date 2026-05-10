spec = {
    "module":  "BUGGY-ESCROW-SPEC",
    "imports": ["VERIFICATION"],

    "contracts": {
        "ESCROW": {
            "artifact": {
                "bin_runtime_file": "specs/build/BuggyEscrow.bin-runtime"
            },
            "layout": {
                "escrowToken": {"slot": 0, "value": "address"},
                "admin":       {"slot": 1, "value": "address"},
            }
        },
        "TOKEN": {
            "artifact": {
                "bin_runtime_file": "specs/build/VaultToken.bin-runtime"
            },
            "layout": {
                "balances":    {"slot": 0, "key": "address", "value": "uint256"},
                "totalSupply": {"slot": 1, "value": "uint256"},
                "owner":       {"slot": 2, "value": "address"},
            }
        }
    },

    "symbols": {
        "ESCROW":      "address",
        "TOKEN":       "address",
        "ADMIN":       "address",
        "BENEFICIARY": "address",
        "AMT":         "uint256",
        "BAL_BEN":     "uint256",
        "BAL_ADM":     "uint256",
        "TS":          "uint256",
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "release_to_beneficiary",
            "pre": {
                "accounts": {
                    "ESCROW": {
                        "storage": {
                            "escrowToken": "TOKEN",
                            "admin":       "ADMIN",
                        }
                    },
                    "TOKEN": {
                        "storage": {
                            "balances[BENEFICIARY]": "BAL_BEN",
                            "balances[ADMIN]":       "BAL_ADM",
                            "totalSupply":           "TS",
                            "owner":                 "ESCROW",
                        }
                    }
                }
            },
            "call": {
                "from":  "ADMIN",
                "to":    "ESCROW",
                "value": 0,
                "fn":    "release(address,uint256)",
                "args":  ["BENEFICIARY:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "accounts": {
                    "ESCROW": {
                        "storage": {
                            "escrowToken": "TOKEN",
                            "admin":       "ADMIN",
                        }
                    },
                    "TOKEN": {
                        "storage": {
                            "balances[BENEFICIARY]": "BAL_BEN +Int AMT",
                            "totalSupply":           "TS +Int AMT",
                            "owner":                 "ESCROW",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(TOKEN)",
                "TOKEN >Int 9",
                "#rangeUInt(256, BAL_BEN)",
                "#rangeUInt(256, BAL_ADM)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "BAL_ADM +Int AMT <Int pow256",
                "TS +Int AMT <Int pow256",
                "ADMIN =/=Int BENEFICIARY",
                "ADMIN =/=Int ESCROW",
                "ADMIN =/=Int TOKEN",
                "BENEFICIARY =/=Int ESCROW",
                "BENEFICIARY =/=Int TOKEN",
                "ESCROW =/=Int TOKEN",
            ]
        },

    ]
}
