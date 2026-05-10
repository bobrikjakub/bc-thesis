spec = {
    "module": "SIMPLE-POINTS-SPEC",
    "imports": ["VERIFICATION"],

    "artifact": {
        "bin_runtime_file": "specs/build/SimplePoints.bin-runtime"
    },

    "symbols": {
        "CONTRACT": "address",
        "OWNER":    "address",
        "ATTACKER": "address",
        "TO":       "address",
        "SENDER":   "address",
        "AMT":      "uint256",
        "PT":       "uint256",
        "PS":       "uint256",
        "TP":       "uint256",
    },

    "layout": {
        "points":      {"slot": 0, "key": "address", "value": "uint256"},
        "totalPoints": {"slot": 1, "value": "uint256"},
        "owner":       {"slot": 2, "value": "address"},
    },

    "pin_entry": True,
    "useGas": False,

    "claims": [
        {
            "name": "mint_owner_success",
            "pre": {
                "storage": {
                    "points[TO]":  "PT",
                    "totalPoints": "TP",
                    "owner":       "OWNER",
                }
            },
            "call": {
                "from":  "OWNER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "mint(address,uint256)",
                "args":  ["TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "points[TO]":  "PT +Int AMT",
                    "totalPoints": "TP +Int AMT",
                }
            },
            "requires": [
                "#rangeAddress(OWNER)",
                "#rangeAddress(TO)",
                "#rangeUInt(256, PT)",
                "#rangeUInt(256, TP)",
                "AMT >Int 0",
                "PT +Int AMT <Int pow256",
                "TP +Int AMT <Int pow256",
            ]
        },

        {
            "name": "mint_nonowner_reverts",
            "pre": {
                "storage": {
                    "owner": "OWNER",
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
                    "owner": "OWNER",
                }
            },
            "requires": [
                "#rangeAddress(OWNER)",
                "ATTACKER =/=Int OWNER",
            ]
        },

        {
            "name": "transfer_success",
            "pre": {
                "storage": {
                    "points[SENDER]": "PS",
                    "points[TO]":     "PT",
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
                    "points[SENDER]": "PS -Int AMT",
                    "points[TO]":     "PT +Int AMT",
                }
            },
            "requires": [
                "#rangeUInt(256, PS)",
                "#rangeUInt(256, PT)",
                "AMT <=Int PS",
                "PT +Int AMT <Int pow256",
                "SENDER =/=Int TO",
            ]
        },

        {
            "name": "transfer_insufficient_reverts",
            "pre": {
                "storage": {
                    "points[SENDER]": "PS",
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
                    "points[SENDER]": "PS",
                }
            },
            "requires": [
                "#rangeUInt(256, PS)",
                "AMT >Int PS",
            ]
        },

    ]
}
