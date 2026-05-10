// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title SimpleBank
/// @notice Very small Ether bank: users can deposit and withdraw ETH.
/// @dev Designed to be KEVM-friendly for formal verification:
///      - No external contract calls except plain ETH transfer.
///      - balances lives in slot 0; totalDeposits in slot 1.
contract SimpleBank { 
    /// @notice User balances in wei.
    /// @dev First state variable -> mapping lives at storage slot 0.
    mapping(address => uint256) public balances; // slot 0

    /// @notice Total amount ever deposited minus withdrawn.
    /// @dev Second state variable -> lives at storage slot 1.
    uint256 public totalDeposits; // slot 1

    event Deposited(address indexed from, uint256 amount);
    event Withdrawn(address indexed to, uint256 amount);

    /// @notice Deposit ETH into the bank.
    /// @dev Updates both balances[msg.sender] and totalDeposits.
    function deposit() external payable {
        require(msg.value > 0, "zero deposit");

        balances[msg.sender] += msg.value;
        totalDeposits += msg.value;

        emit Deposited(msg.sender, msg.value);
    }

    /// @notice Withdraw a specific amount of ETH.
    /// @param amount Amount of wei to withdraw.
    function withdraw(uint256 amount) external {
        uint256 bal = balances[msg.sender];
        require(bal >= amount, "insufficient balance");
        require(amount > 0, "zero withdraw");

        // Effects
        balances[msg.sender] = bal - amount;
        totalDeposits -= amount;

        // Interaction (ETH transfer)
        payable(msg.sender).transfer(amount);

        emit Withdrawn(msg.sender, amount);
    }

    /// @notice View helper: get this contract's ETH balance.
    function bankBalance() external view returns (uint256) {
        return address(this).balance;
    }
}