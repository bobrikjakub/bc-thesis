requires "evm.md"
requires "abi.md"
requires "buf.md"
requires "serialization.md"

module SIMPLE-ESCROW-CANCEL-SPEC
  imports VERIFICATION

  claim
    <kevm>
      <k> #execute => #halt </k>
      <exit-code> _ </exit-code>
      <mode> NORMAL </mode>
      <schedule> ISTANBUL </schedule>
      <useGas> true </useGas>
      <ethereum>
        <evm>
          <statusCode> _ => EVMC_SUCCESS </statusCode>
          <callState>
            <id> ESCROW:Int </id>
            <caller> SENDER:Int </caller>
            <callValue> 0 </callValue>
            <callData> #abiCallData("cancel(address,uint256)", #address(BENEF), #uint256(AMT)) </callData>
            <codeAddr> ESCROW </codeAddr>
            <program> #parseByteStack("...") </program>
            ...
          </callState>
          ...
        </evm>
        <network>
          <accounts>
            <account>
              <acctID> ESCROW </acctID>
              <balance> _ </balance>
              <code> #parseByteStack("...") </code>
        <storage>
          (K_ESCROWS_SENDER_BENEF |-> B)
          REST:Map
        =>
          (K_ESCROWS_SENDER_BENEF |-> B -Int AMT)
          REST
        </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            <account>
              <acctID> SENDER </acctID>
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
  requires #rangeAddress(ESCROW) andBool #rangeAddress(SENDER) andBool #rangeAddress(BENEF) andBool #rangeUInt(256, AMT) andBool AMT <=Int B andBool AMT >Int 0

  claim
    <kevm>
      <k> #execute => #halt </k>
      <exit-code> _ </exit-code>
      <mode> NORMAL </mode>
      <schedule> ISTANBUL </schedule>
      <useGas> true </useGas>
      <ethereum>
        <evm>
          <statusCode> _ => EVMC_REVERT </statusCode>
          <callState>
            <id> ESCROW:Int </id>
            <caller> SENDER:Int </caller>
            <callValue> 0 </callValue>
            <callData> #abiCallData("cancel(address,uint256)", #address(BENEF), #uint256(AMT)) </callData>
            <codeAddr> ESCROW </codeAddr>
            <program> #parseByteStack("...") </program>
            ...
          </callState>
          ...
        </evm>
        <network>
          <accounts>
            <account>
              <acctID> ESCROW </acctID>
              <balance> _ </balance>
              <code> #parseByteStack("...") </code>
        <storage>
          (K_ESCROWS_SENDER_BENEF |-> B)
          REST:Map
        =>
          (K_ESCROWS_SENDER_BENEF |-> B)
          REST
        </storage>
              <origStorage> _ </origStorage>
              <transientStorage> _ </transientStorage>
              <nonce> _ </nonce>
            </account>
            <account>
              <acctID> SENDER </acctID>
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
  requires #rangeAddress(ESCROW) andBool #rangeAddress(SENDER) andBool #rangeAddress(BENEF) andBool #rangeUInt(256, AMT) andBool AMT >Int B

endmodule
