// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title BuggyBank
/// @notice Tracks token-style deposits per user.
///
///         BUG: withdraw() wraps inside an unchecked block with no prior balance
///         check.  In Solidity >=0.8 normal arithmetic reverts on underflow, but
///         the unchecked block disables that protection.  When
///         amount > balances[msg.sender] the EVM SUB silently wraps to
///         2^256 - (amount - balance), corrupting both balances[msg.sender] and
///         totalDeposits instead of reverting.
///
/// Storage layout:
///   slot 0  mapping(address => uint256)  balances
///   slot 1  uint256                      totalDeposits
contract BuggyBank {
    mapping(address => uint256) public balances;
    uint256 public totalDeposits;

    error ZeroAmount();

    function deposit(uint256 amount) external {
        if (amount == 0) revert ZeroAmount();
        require(balances[msg.sender] + amount >= amount, "overflow");
        balances[msg.sender] += amount;
        totalDeposits        += amount;
    }

    /// BUG: missing `require(balances[msg.sender] >= amount)` before the block.
    /// Without that guard, any caller can underflow their own balance and corrupt
    /// totalDeposits.
    function withdraw(uint256 amount) external {
        unchecked {
            balances[msg.sender] -= amount;   // wraps when amount > balances[msg.sender]
            totalDeposits        -= amount;   // also wraps
        }
    }
}
