# Verification spec for Allowance.sol
#
# Demonstrates the ERC20 approve/transferFrom allowance pattern.  The key
# verification challenge is the nested mapping `allowances[owner][spender]`,
# whose storage slot requires two consecutive Keccak applications:
#
#   K_ALLOWANCES_OWNER_SPENDER ==Int
#     keccak(#buf(32, SPENDER) +Bytes
#       #buf(32, keccak(#buf(32, OWNER) +Bytes #buf(32, 1))))
#
# Six claims cover every function and relevant failure mode:
#
#   mint         – success (admin), revert (non-admin)
#   approve      – success (sets allowances[OWNER][SPENDER])
#   transferFrom – success, revert (insufficient allowance),
#                           revert (insufficient balance)


spec = {
    "module":  "ALLOWANCE-SPEC",
    "imports": ["VERIFICATION"],

    "artifact": {
        "bin_runtime_file": "specs/build/Allowance.bin-runtime"
    },

    "symbols": {
        "CONTRACT": "address",
        "ADMIN":    "address",
        "OWNER":    "address",
        "SPENDER":  "address",
        "TO":       "address",
        "AMT":      "uint256",
        "BAL":      "uint256",
        "BAL_TO":   "uint256",
        "ALLOW":    "uint256",
        "TS":       "uint256",
    },

    "layout": {
        "balances":    {"slot": 0, "key": "address",         "value": "uint256"},
        "allowances":  {"slot": 1, "key": "address,address", "value": "uint256"},
        "totalSupply": {"slot": 2, "value": "uint256"},
        "admin":       {"slot": 3, "value": "address"},
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "mint_admin_success",
            "pre": {
                "storage": {
                    "balances[OWNER]": "BAL",
                    "totalSupply":     "TS",
                    "admin":           "ADMIN",
                }
            },
            "call": {
                "from":  "ADMIN",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "mint(address,uint256)",
                "args":  ["OWNER:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "balances[OWNER]": "BAL +Int AMT",
                    "totalSupply":     "TS +Int AMT",
                    "admin":           "ADMIN",
                }
            },
            "requires": [
                "#rangeAddress(ADMIN)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "BAL +Int AMT <Int pow256",
                "TS +Int AMT <Int pow256",
            ]
        },

        {
            "name": "mint_nonadmin_reverts",
            "pre": {
                "storage": {
                    "admin": "ADMIN",
                }
            },
            "call": {
                "from":  "SPENDER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "mint(address,uint256)",
                "args":  ["OWNER:address", "AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "admin": "ADMIN",
                }
            },
            "requires": [
                "#rangeAddress(ADMIN)",
                "SPENDER =/=Int ADMIN",
            ]
        },

        {
            "name": "approve_sets_allowance",
            "pre": {
                "storage": {
                    "allowances[OWNER,SPENDER]": "ALLOW",
                }
            },
            "call": {
                "from":  "OWNER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "approve(address,uint256)",
                "args":  ["SPENDER:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "allowances[OWNER,SPENDER]": "AMT",
                }
            },
            "requires": [
                "#rangeAddress(OWNER)",
                "#rangeUInt(256, ALLOW)",
                "OWNER =/=Int SPENDER",
            ]
        },

        {
            "name": "transferFrom_success",
            "pre": {
                "storage": {
                    "balances[OWNER]":           "BAL",
                    "balances[TO]":              "BAL_TO",
                    "allowances[OWNER,SPENDER]": "ALLOW",
                }
            },
            "call": {
                "from":  "SPENDER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "transferFrom(address,address,uint256)",
                "args":  ["OWNER:address", "TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "storage": {
                    "balances[OWNER]":           "BAL -Int AMT",
                    "balances[TO]":              "BAL_TO +Int AMT",
                    "allowances[OWNER,SPENDER]": "ALLOW -Int AMT",
                }
            },
            "requires": [
                "#rangeAddress(OWNER)",
                "#rangeAddress(SPENDER)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, BAL_TO)",
                "#rangeUInt(256, ALLOW)",
                "AMT >Int 0",
                "AMT <=Int BAL",
                "AMT <=Int ALLOW",
                "BAL_TO +Int AMT <Int pow256",
                "OWNER =/=Int TO",
                "OWNER =/=Int SPENDER",
            ]
        },

        {
            "name": "transferFrom_insufficient_allowance_reverts",
            "pre": {
                "storage": {
                    "balances[OWNER]":           "BAL",
                    "allowances[OWNER,SPENDER]": "ALLOW",
                }
            },
            "call": {
                "from":  "SPENDER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "transferFrom(address,address,uint256)",
                "args":  ["OWNER:address", "TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "balances[OWNER]":           "BAL",
                    "allowances[OWNER,SPENDER]": "ALLOW",
                }
            },
            "requires": [
                "#rangeAddress(OWNER)",
                "#rangeAddress(SPENDER)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, ALLOW)",
                "AMT >Int 0",
                "AMT <=Int BAL",
                "AMT >Int ALLOW",
            ]
        },

        {
            "name": "transferFrom_insufficient_balance_reverts",
            "pre": {
                "storage": {
                    "balances[OWNER]":           "BAL",
                    "allowances[OWNER,SPENDER]": "ALLOW",
                }
            },
            "call": {
                "from":  "SPENDER",
                "to":    "CONTRACT",
                "value": 0,
                "fn":    "transferFrom(address,address,uint256)",
                "args":  ["OWNER:address", "TO:address", "AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "storage": {
                    "balances[OWNER]":           "BAL",
                    "allowances[OWNER,SPENDER]": "ALLOW",
                }
            },
            "requires": [
                "#rangeAddress(OWNER)",
                "#rangeAddress(SPENDER)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, ALLOW)",
                "AMT >Int 0",
                "AMT >Int BAL",
                "AMT <=Int ALLOW",
            ]
        },

    ]
}
