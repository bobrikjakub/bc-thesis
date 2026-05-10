// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// Mintable/burnable reward token; only the owner (the RewardPool) may mint or burn.
///
/// Storage layout:
///   slot 0  mapping(address => uint256)  balances
///   slot 1  uint256                      totalSupply
///   slot 2  address                      owner
contract RewardToken {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;
    address public owner;

    error NotOwner();
    error ZeroAmount();
    error InsufficientBalance();

    constructor() {
        owner = msg.sender;
    }

    function mint(address to, uint256 amount) external {
        if (msg.sender != owner) revert NotOwner();
        if (amount == 0)         revert ZeroAmount();
        balances[to] += amount;
        totalSupply  += amount;
    }

    function burn(address from, uint256 amount) external {
        if (msg.sender != owner)     revert NotOwner();
        if (amount == 0)             revert ZeroAmount();
        if (balances[from] < amount) revert InsufficientBalance();
        balances[from] -= amount;
        totalSupply    -= amount;
    }
}
