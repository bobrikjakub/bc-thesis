// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Minimal mintable/burnable token whose sole owner is the vault.
///
/// The vault contract is set as the owner at construction time and is the
/// only account authorised to mint or burn.  This mirrors the relationship
/// between SimplePoints and PointsAirdrop, but drives a different cross-
/// contract scenario: the vault burns tokens on deposit and mints them back
/// on withdrawal.
///
/// Storage layout (important for verification specs):
///   slot 0  mapping(address => uint256)  balances
///   slot 1  uint256                      totalSupply
///   slot 2  address                      owner
contract VaultToken {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;
    address public owner;

    error NotOwner();
    error InsufficientBalance();
    error ZeroAmount();

    constructor() {
        owner = msg.sender;
    }

    /// @notice Owner mints `amount` tokens to `to`.
    function mint(address to, uint256 amount) external {
        if (msg.sender != owner) revert NotOwner();
        if (amount == 0)         revert ZeroAmount();
        balances[to] += amount;
        totalSupply  += amount;
    }

    /// @notice Owner burns `amount` tokens from `from`.
    function burn(address from, uint256 amount) external {
        if (msg.sender != owner)       revert NotOwner();
        if (amount == 0)               revert ZeroAmount();
        if (balances[from] < amount)   revert InsufficientBalance();
        balances[from] -= amount;
        totalSupply    -= amount;
    }
}
