// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Minimal ERC20-like token with only balances and transfer.
///         IMPORTANT: `balances` is the FIRST state variable -> mapping lives at slot 0.
contract SimpleERC20 {
    mapping(address => uint256) public balances; // slot 0

    event Transfer(address indexed from, address indexed to, uint256 value);

    constructor(uint256 initialSupply) {
        balances[msg.sender] = initialSupply;
        emit Transfer(address(0), msg.sender, initialSupply);
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        uint256 fromBal = balances[msg.sender];
        require(fromBal >= amount, "insufficient");
        unchecked {
            balances[msg.sender] = fromBal - amount;
            balances[to] += amount;
        }
        emit Transfer(msg.sender, to, amount);
        return true;
    }
}