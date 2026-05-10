requires "evm.md"
requires "abi.md"
requires "buf.md"
requires "serialization.md"

module SIMPLE-BANK-WITHDRAW-SPEC
  imports VERIFICATION

  claim
    <kevm>
      <k> #execute => #halt </k>
      <exit-code> _ </exit-code>
      <mode> NORMAL </mode>
      <schedule> SHANGHAI </schedule>
      <useGas> true </useGas>
      <ethereum>
        <evm>
          <statusCode> _ => EVMC_SUCCESS </statusCode>
          <callState>
            <id> BANK:Int </id>
            <caller> USER:Int </caller>
            <callValue> 0 </callValue>
            <callData> #abiCallData("withdraw", #uint256(AMT)) </callData>
            <codeAddr> BANK </codeAddr>
            <program> #parseByteStack("...") </program>
            ...
          </callState>
          ...
        </evm>
        <network>
          <accounts>
            <account>
              <acctID> BANK </acctID>
              <balance> _ </balance>
              <code> #parseByteStack("...") </code>
        <storage>
          (1 |-> TD)
          (K_BALANCES_USER |-> B)
          REST:Map
        =>
          (1 |-> TD -Int AMT)
          (K_BALANCES_USER |-> B -Int AMT)
          REST
        </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            <account>
              <acctID> USER </acctID>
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
  requires #rangeAddress(BANK) andBool #rangeAddress(USER) andBool #rangeUInt(256, AMT) andBool K_BALANCES_USER ==Int keccak(#buf(32, USER) +Bytes #buf(32, 0)) andBool notBool (K_BALANCES_USER in_keys(REST)) andBool AMT <=Int B andBool AMT >Int 0

  claim
    <kevm>
      <k> #execute => #halt </k>
      <exit-code> _ </exit-code>
      <mode> NORMAL </mode>
      <schedule> SHANGHAI </schedule>
      <useGas> true </useGas>
      <ethereum>
        <evm>
          <statusCode> _ => EVMC_REVERT </statusCode>
          <callState>
            <id> BANK:Int </id>
            <caller> USER:Int </caller>
            <callValue> 0 </callValue>
            <callData> #abiCallData("withdraw", #uint256(AMT)) </callData>
            <codeAddr> BANK </codeAddr>
            <program> #parseByteStack("...") </program>
            ...
          </callState>
          ...
        </evm>
        <network>
          <accounts>
            <account>
              <acctID> BANK </acctID>
              <balance> _ </balance>
              <code> #parseByteStack("...") </code>
        <storage>
          (1 |-> TD)
          (K_BALANCES_USER |-> B)
          REST:Map
        =>
          (1 |-> TD)
          (K_BALANCES_USER |-> B)
          REST
        </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            <account>
              <acctID> USER </acctID>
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
  requires #rangeAddress(BANK) andBool #rangeAddress(USER) andBool #rangeUInt(256, AMT) andBool K_BALANCES_USER ==Int keccak(#buf(32, USER) +Bytes #buf(32, 0)) andBool notBool (K_BALANCES_USER in_keys(REST)) andBool AMT >Int B andBool AMT >Int 0

endmodule
