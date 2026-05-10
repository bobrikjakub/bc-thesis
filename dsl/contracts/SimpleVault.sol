// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Interface for the VaultToken mint/burn functions.
interface IVaultToken {
    function mint(address to,   uint256 amount) external;
    function burn(address from, uint256 amount) external;
}

/// @notice Vault that uses VaultToken as its accounting token.
///
/// Depositing burns the caller's VaultToken (reducing external supply) and
/// records the amount in the vault's internal ledger.  Withdrawing is the
/// mirror operation: the ledger balance is reduced and VaultToken is minted
/// back to the caller.
///
/// For verification, SimpleVault must be the owner of the VaultToken contract
/// so that its mint/burn calls are authorised.
///
/// Storage layout (important for verification specs):
///   slot 0  mapping(address => uint256)  deposits
///   slot 1  address                      token   (IVaultToken)
///   slot 2  address                      admin
contract SimpleVault {
    mapping(address => uint256) public deposits;
    IVaultToken public token;
    address public admin;

    error NotAdmin();
    error InsufficientDeposit();
    error ZeroAmount();

    constructor(address tokenAddr) {
        token = IVaultToken(tokenAddr);
        admin = msg.sender;
    }

    /// @notice Burn `amount` VaultTokens from the caller and record the deposit.
    function deposit(uint256 amount) external {
        if (amount == 0) revert ZeroAmount();
        token.burn(msg.sender, amount);   // cross-contract call
        deposits[msg.sender] += amount;
    }

    /// @notice Reduce the caller's vault balance and mint VaultTokens back.
    function withdraw(uint256 amount) external {
        if (amount == 0)                    revert ZeroAmount();
        if (deposits[msg.sender] < amount)  revert InsufficientDeposit();
        deposits[msg.sender] -= amount;
        token.mint(msg.sender, amount);   // cross-contract call
    }
}
