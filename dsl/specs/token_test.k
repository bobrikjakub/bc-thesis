requires "evm.md"
requires "abi.md"
requires "buf.md"
requires "serialization.md"

module TOKEN-ONLY-OWNER-MINT-SPEC
  imports VERIFICATION

  claim
    <kevm>
      <k> #execute => #halt </k>
      <exit-code> _ </exit-code>
      <mode> NORMAL </mode>
      <schedule> SHANGHAI </schedule>
      <useGas> false </useGas>
      <ethereum>
        <evm>
          <statusCode> _ => EVMC_REVERT </statusCode>
          <output> _ => ?_ </output>
          <callState>
            <id> TOKEN:Int </id>
            <caller> FROM:Int </caller>
            <callValue> 0 </callValue>
            <callData> #abiCallData("mint", #address(TO), #uint256(AMT)) </callData>
            <codeAddr> TOKEN </codeAddr>
            <program> #parseByteStack("608060405234801561000f575f5ffd5b506004361061003f575f3560e01c806340c10f191461004357806370a08231146100585780638da5cb5b1461008a575b5f5ffd5b610056610051366004610129565b6100b4565b005b610077610066366004610151565b60016020525f908152604090205481565b6040519081526020015b60405180910390f35b5f5461009c906001600160a01b031681565b6040516001600160a01b039091168152602001610081565b5f546001600160a01b031633146100de576040516330cd747160e01b815260040160405180910390fd5b6001600160a01b0382165f9081526001602052604081208054839290610105908490610171565b90915550505050565b80356001600160a01b0381168114610124575f5ffd5b919050565b5f5f6040838503121561013a575f5ffd5b6101438361010e565b946020939093013593505050565b5f60208284031215610161575f5ffd5b61016a8261010e565b9392505050565b8082018082111561019057634e487b7160e01b5f52601160045260245ffd5b9291505056fea2646970667358221220bf449c5b9d8ce350f0e7bcae24e22361c8792372406b7e7b99fde66ca0b5b5f264736f6c634300081e0033") </program>
            <pc> 0 => ?_ </pc>
            <wordStack> .WordStack => ?_ </wordStack>
            <localMem> b"" => ?_ </localMem>
            <memoryUsed> 0 => ?_ </memoryUsed>
            <static> false => ?_ </static>
            <callDepth> 0 => ?_ </callDepth>
            <gas> 3000000 => ?_ </gas>
            <callGas> 3000000 => ?_ </callGas>
            <jumpDests> #computeValidJumpDests(#parseByteStack("608060405234801561000f575f5ffd5b506004361061003f575f3560e01c806340c10f191461004357806370a08231146100585780638da5cb5b1461008a575b5f5ffd5b610056610051366004610129565b6100b4565b005b610077610066366004610151565b60016020525f908152604090205481565b6040519081526020015b60405180910390f35b5f5461009c906001600160a01b031681565b6040516001600160a01b039091168152602001610081565b5f546001600160a01b031633146100de576040516330cd747160e01b815260040160405180910390fd5b6001600160a01b0382165f9081526001602052604081208054839290610105908490610171565b90915550505050565b80356001600160a01b0381168114610124575f5ffd5b919050565b5f5f6040838503121561013a575f5ffd5b6101438361010e565b946020939093013593505050565b5f60208284031215610161575f5ffd5b61016a8261010e565b9392505050565b8082018082111561019057634e487b7160e01b5f52601160045260245ffd5b9291505056fea2646970667358221220bf449c5b9d8ce350f0e7bcae24e22361c8792372406b7e7b99fde66ca0b5b5f264736f6c634300081e0033")) => ?_ </jumpDests>
            ...
          </callState>
          ...
        </evm>
        <network>
          <accounts>
            <account>
              <acctID> TOKEN </acctID>
              <balance> _ </balance>
              <code> #parseByteStack("608060405234801561000f575f5ffd5b506004361061003f575f3560e01c806340c10f191461004357806370a08231146100585780638da5cb5b1461008a575b5f5ffd5b610056610051366004610129565b6100b4565b005b610077610066366004610151565b60016020525f908152604090205481565b6040519081526020015b60405180910390f35b5f5461009c906001600160a01b031681565b6040516001600160a01b039091168152602001610081565b5f546001600160a01b031633146100de576040516330cd747160e01b815260040160405180910390fd5b6001600160a01b0382165f9081526001602052604081208054839290610105908490610171565b90915550505050565b80356001600160a01b0381168114610124575f5ffd5b919050565b5f5f6040838503121561013a575f5ffd5b6101438361010e565b946020939093013593505050565b5f60208284031215610161575f5ffd5b61016a8261010e565b9392505050565b8082018082111561019057634e487b7160e01b5f52601160045260245ffd5b9291505056fea2646970667358221220bf449c5b9d8ce350f0e7bcae24e22361c8792372406b7e7b99fde66ca0b5b5f264736f6c634300081e0033") </code>
        <storage>
          (0 |-> OWNER:Int)
          REST:Map
        =>
          (0 |-> OWNER:Int)
          REST
        </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            <account>
              <acctID> FROM </acctID>
              <balance> _ </balance>
              <code> _ </code>
              <storage> _ </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            <account>
              <acctID> TO </acctID>
              <balance> _ </balance>
              <code> _ </code>
              <storage> _ </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            ...
          </accounts>
          ...
        </network>
      </ethereum>
    </kevm>
  requires #rangeAddress(TOKEN) andBool #rangeAddress(FROM) andBool #rangeAddress(TO) andBool #rangeUInt(256, AMT) andBool #rangeAddress(OWNER) andBool AMT >Int 0 andBool FROM =/=Int OWNER andBool FROM =/=Int TOKEN andBool TO =/=Int 0 andBool TO =/=Int TOKEN

endmodule
