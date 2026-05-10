// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Token with separate admin and minter roles.
///
/// The admin account controls who is allowed to mint; the minter account
/// performs the actual minting.  Neither role is required to match the other,
/// so the two privileges can be delegated independently.
///
/// Storage layout (important for verification specs):
///   slot 0  mapping(address => uint256)  balances
///   slot 1  uint256                      totalSupply
///   slot 2  address                      admin
///   slot 3  address                      minter
contract RoleToken {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;
    address public admin;
    address public minter;

    error NotAdmin();
    error NotMinter();
    error InsufficientBalance();
    error ZeroAmount();

    constructor() {
        admin  = msg.sender;
        minter = msg.sender;
    }

    /// @notice Admin assigns a new minter address.
    function setMinter(address newMinter) external {
        if (msg.sender != admin) revert NotAdmin();
        minter = newMinter;
    }

    /// @notice Minter creates new tokens and credits a recipient.
    function mint(address to, uint256 amount) external {
        if (msg.sender != minter) revert NotMinter();
        if (amount == 0)          revert ZeroAmount();
        balances[to] += amount;
        totalSupply  += amount;
    }

    /// @notice Caller transfers tokens from their own balance to another address.
    function transfer(address to, uint256 amount) external {
        if (amount == 0)                    revert ZeroAmount();
        if (balances[msg.sender] < amount)  revert InsufficientBalance();
        balances[msg.sender] -= amount;
        balances[to]         += amount;
    }
}
