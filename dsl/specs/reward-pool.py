spec = {
    "module":  "REWARD-POOL-SPEC",
    "imports": ["VERIFICATION"],

    "contracts": {
        "REWARDPOOL": {
            "artifact": {
                "bin_runtime_file": "specs/build/RewardPool.bin-runtime"
            },
            "layout": {
                "rewardToken": {"slot": 0, "value": "address"},
                "stakes":      {"slot": 1, "key": "address", "value": "uint256"},
                "owner":       {"slot": 2, "value": "address"},
            }
        },
        "REWARDTOKEN": {
            "artifact": {
                "bin_runtime_file": "specs/build/RewardToken.bin-runtime"
            },
            "layout": {
                "balances":    {"slot": 0, "key": "address", "value": "uint256"},
                "totalSupply": {"slot": 1, "value": "uint256"},
                "owner":       {"slot": 2, "value": "address"},
            }
        }
    },

    "symbols": {
        "REWARDPOOL":  "address",
        "REWARDTOKEN": "address",
        "USER":        "address",
        "AMT":         "uint256",
        "STAKE":       "uint256",
        "BAL":         "uint256",
        "SUPPLY":      "uint256",
    },

    "pin_entry": True,
    "useGas":    False,

    "claims": [
        {
            "name": "claim_reward_success",
            "pre": {
                "accounts": {
                    "REWARDPOOL": {
                        "storage": {
                            "rewardToken":  "REWARDTOKEN",
                            "stakes[USER]": "STAKE",
                        }
                    },
                    "REWARDTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL",
                            "totalSupply":    "SUPPLY",
                            "owner":          "REWARDPOOL",
                        }
                    }
                }
            },
            "call": {
                "from":  "USER",
                "to":    "REWARDPOOL",
                "value": 0,
                "fn":    "claimReward(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "success",
                "accounts": {
                    "REWARDPOOL": {
                        "storage": {
                            "rewardToken":  "REWARDTOKEN",
                            "stakes[USER]": "STAKE -Int AMT",
                        }
                    },
                    "REWARDTOKEN": {
                        "storage": {
                            "balances[USER]": "BAL +Int AMT",
                            "totalSupply":    "SUPPLY +Int AMT",
                            "owner":          "REWARDPOOL",
                        }
                    }
                }
            },
            "requires": [
                "#rangeAddress(REWARDTOKEN)",
                "#rangeUInt(256, STAKE)",
                "#rangeUInt(256, BAL)",
                "#rangeUInt(256, SUPPLY)",
                "AMT >Int 0",
                "AMT <=Int STAKE",
                "BAL +Int AMT <Int pow256",
                "SUPPLY +Int AMT <Int pow256",
                "REWARDTOKEN >Int 9",
                "REWARDPOOL =/=Int REWARDTOKEN",
                "USER =/=Int REWARDPOOL",
                "USER =/=Int REWARDTOKEN",
            ]
        },

        {
            "name": "claim_reward_insufficient_stake_reverts",
            "pre": {
                "accounts": {
                    "REWARDPOOL": {
                        "storage": {
                            "stakes[USER]": "STAKE",
                        }
                    }
                }
            },
            "call": {
                "from":  "USER",
                "to":    "REWARDPOOL",
                "value": 0,
                "fn":    "claimReward(uint256)",
                "args":  ["AMT:uint256"]
            },
            "post": {
                "status": "revert",
                "accounts": {
                    "REWARDPOOL": {
                        "storage": {
                            "stakes[USER]": "STAKE",
                        }
                    }
                }
            },
            "requires": [
                "#rangeUInt(256, STAKE)",
                "AMT >Int 0",
                "AMT >Int STAKE",
                "USER =/=Int REWARDPOOL",
            ]
        },

    ]
}
