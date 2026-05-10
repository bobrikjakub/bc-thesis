spec = {
    "module":  "SIMPLE-ESCROW-CANCEL-SPEC",
    "imports": ["VERIFICATION"],

    "artifact": {
        "bin_runtime_file": "specs/build/SimpleEscrow.bin-runtime"
    },

    "symbols": {
        "ESCROW": "address",
        "SENDER": "address",
        "BENEF":  "address",
        "AMT":    "uint256",
        "B":      "uint256" 
    },

    "layout": {
        "escrows": { "slot": 0, "key": "address,address", "value": "uint256" }
    },

    "claims": [
        {
            "name": "cancel_updates_escrow",
            "pre": {
                "storage": {
                    "escrows[SENDER,BENEF]": "B"
                }
            },
            "call": {
                "from":  "SENDER",
                "to":    "ESCROW",
                "value": 0,
                "fn":    "cancel(address,uint256)",
                "args": [
                    "BENEF:address",
                    "AMT:uint256"
                ]
            },
            "post": {
                "status":  "success",
                "storage": {
                    "escrows[SENDER,BENEF]": "B -Int AMT"
                }
            },
            "requires": [
                "AMT <=Int B",
                "AMT >Int 0"
            ]
        },

        {
            "name": "cancel_insufficient_reverts",
            "pre": {
                "storage": {
                    "escrows[SENDER,BENEF]": "B"
                }
            },
            "call": {
                "from":  "SENDER",
                "to":    "ESCROW",
                "value": 0,
                "fn":    "cancel(address,uint256)",
                "args": [
                    "BENEF:address",
                    "AMT:uint256"
                ]
            },
            "post": {
                "status":  "revert",
                "storage": {
                    "escrows[SENDER,BENEF]": "B"
                }
            },
            "requires": [
                "AMT >Int B"
            ]
        }
    ]
}