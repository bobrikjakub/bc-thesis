spec = {
    "module":  "VAULT-SPEC",
    "imports": ["VERIFICATION"],

    "contracts": {
        "VAULT": {
            "artifact": {
                "bin_runtime_file": "specs/build/SimpleVault.bin-runtime"
            },
            "layout": {
                "deposits": {"slot": 0, "key": "address", "value": "uint256"},
                "token":    {"slot": 1, "value": "address"},
                "admin":    {"slot": 2, "value": "address"},
            }
        },
        "VAULTTOKEN": {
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
        "VAULT":      "address",
        "VAULTTOKEN": "address",
        "USER":       "address",
        "AMT":        "uint256",
        "DEP":        "uint256",
        "BAL":        "uint256",
        "TS":         "uint256",
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "deposit_success",
            "pre": {
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "TS",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "call": {
                "from":  "USER",
                "to":    "VAULT",
                "value": 0,
                "fn":    "deposit(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "success",
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP +Int AMT",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL -Int AMT",
                            "totalSupply":    "TS -Int AMT",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(VAULTTOKEN)",
                "#rangeUInt(256, DEP)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "AMT <=Int BAL",
                "DEP +Int AMT <Int pow256",
                "VAULT =/=Int VAULTTOKEN",
                "USER =/=Int VAULT",
                "USER =/=Int VAULTTOKEN",
            ]
        },

        {
            "name": "deposit_insufficient_token_balance_reverts",
            "pre": {
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "TS",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "call": {
                "from":  "USER",
                "to":    "VAULT",
                "value": 0,
                "fn":    "deposit(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "TS",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(VAULTTOKEN)",
                "#rangeUInt(256, DEP)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "AMT >Int BAL",
                "VAULT =/=Int VAULTTOKEN",
                "USER =/=Int VAULT",
                "USER =/=Int VAULTTOKEN",
            ]
        },

        {
            "name": "withdraw_success",
            "pre": {
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "TS",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "call": {
                "from":  "USER",
                "to":    "VAULT",
                "value": 0,
                "fn":    "withdraw(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "success",
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP -Int AMT",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL +Int AMT",
                            "totalSupply":    "TS +Int AMT",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(VAULTTOKEN)",
                "#rangeUInt(256, DEP)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "AMT <=Int DEP",
                "BAL +Int AMT <Int pow256",
                "TS +Int AMT <Int pow256",
                "VAULT =/=Int VAULTTOKEN",
                "USER =/=Int VAULT",
                "USER =/=Int VAULTTOKEN",
            ]
        },

        {
            "name": "withdraw_insufficient_deposit_reverts",
            "pre": {
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "TS",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "call": {
                "from":  "USER",
                "to":    "VAULT",
                "value": 0,
                "fn":    "withdraw(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "accounts": {
                    "VAULT": {
                        "storage": {
                            "deposits[USER]": "DEP",
                            "token":          "VAULTTOKEN",
                        }
                    },
                    "VAULTTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "TS",
                            "owner":          "VAULT",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(VAULTTOKEN)",
                "#rangeUInt(256, DEP)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, TS)",
                "AMT >Int 0",
                "AMT >Int DEP",
                "VAULT =/=Int VAULTTOKEN",
                "USER =/=Int VAULT",
                "USER =/=Int VAULTTOKEN",
            ]
        },

    ]
}
