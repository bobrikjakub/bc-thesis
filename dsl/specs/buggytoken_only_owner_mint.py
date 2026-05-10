spec = {
  "module": "BUGGYTOKEN-ONLY-OWNER-MINT-SPEC",
  "imports": ["VERIFICATION"],

  "artifact": {
    "bin_runtime_file": "specs/build/BuggyToken.bin-runtime"
  },

  "symbols": {
    "TOKEN": "address",
    "CALLER": "address",
    "OWNER": "address",
    "AMT": "uint256",
    "B0": "uint256"
  },

  "layout": {
    "bal": { "slot": 1, "key": "address", "value": "uint256" }
  },

  "claims": [
    {
      "name": "mint_by_non_owner_must_revert_and_not_change_balance",

      "pre": { "storage": {
        "bal[OWNER]": "B0"
      }},

      "call": {
        "from": "FROM",
        "to":   "TOKEN",
        "value": 0,
        "fn":   "mint(address,uint256)",
        "args": ["OWNER:address", "AMT:uint256"]
      },

      "post": {
        "status": "revert",
        "storage": {
          "bal[OWNER]": "B0"
        }
      },

      "requires": [
        "FROM =/=Int OWNER",
        "AMT >Int 0"
      ]
    }
  ]
}