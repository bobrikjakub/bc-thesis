spec = {
    "module":  "POINTS-AIRDROP-SPEC",
    "imports": ["VERIFICATION"],

    "contracts": {
        "AIRDROP": {
            "artifact": {
                "bin_runtime_file": "specs/build/PointsAirdrop.bin-runtime"
            },
            "layout": {
                "owner":  {"slot": 0, "value": "address"},
                "points": {"slot": 1, "value": "address"},
            }
        },
        "POINTS": {
            "artifact": {
                "bin_runtime_file": "specs/build/SimplePoints.bin-runtime"
            },
            "layout": {
                "points":      {"slot": 0, "key": "address", "value": "uint256"},
                "totalPoints": {"slot": 1, "value": "uint256"},
                "owner":       {"slot": 2, "value": "address"},
            }
        }
    },

    "symbols": {
        "AIRDROP":   "address",
        "POINTS":    "address",
        "ADMIN":     "address",
        "RECIPIENT": "address",
        "AMT":       "uint256",
        "PT":        "uint256",
        "TP":        "uint256",
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "airdrop_success",
            "pre": {
                "accounts": {
                    "AIRDROP": {
                        "storage": {
                            "owner":  "ADMIN",
                            "points": "POINTS",
                        }
                    },
                    "POINTS": {
                        "storage": {
                            "points[RECIPIENT]": "PT",
                            "totalPoints":       "TP",
                            "owner":             "AIRDROP",
                        }
                    }
                }
            },
            "call": {
                "from":  "ADMIN",
                "to":    "AIRDROP",
                "value": 0,
                "fn":    "airdrop(address,uint256)",
                "args":  ["RECIPIENT:address", "AMT:uint256"]
            },
            "post": {
                "status": "success",
                "accounts": {
                    "AIRDROP": {
                        "storage": {
                            "owner":  "ADMIN",
                            "points": "POINTS",
                        }
                    },
                    "POINTS": {
                        "storage": {
                            "points[RECIPIENT]": "PT +Int AMT",
                            "totalPoints":       "TP +Int AMT",
                            "owner":             "AIRDROP",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(ADMIN)",
                "#rangeAddress(AIRDROP)",
                "#rangeAddress(POINTS)",
                "#rangeUInt(256, PT)",
                "#rangeUInt(256, TP)",
                "AMT >Int 0",
                "PT +Int AMT <Int pow256",
                "TP +Int AMT <Int pow256",
                "AIRDROP =/=Int POINTS",
                "ADMIN =/=Int AIRDROP",
                "ADMIN =/=Int POINTS",
            ]
        },

        {
            "name": "airdrop_nonowner_reverts",
            "pre": {
                "accounts": {
                    "AIRDROP": {
                        "storage": {
                            "owner": "ADMIN",
                        }
                    }
                }
            },
            "call": {
                "from":  "RECIPIENT",
                "to":    "AIRDROP",
                "value": 0,
                "fn":    "airdrop(address,uint256)",
                "args":  ["RECIPIENT:address", "AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "accounts": {
                    "AIRDROP": {
                        "storage": {
                            "owner": "ADMIN",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(ADMIN)",
                "RECIPIENT =/=Int ADMIN",
            ]
        },

    ]
}
