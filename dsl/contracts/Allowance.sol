// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Token with ERC20-style approve/transferFrom allowance mechanism.
///
/// The owner of tokens can authorise a spender to transfer up to a given
/// amount on their behalf.  The nested allowances mapping is the key
/// verification target: it exercises double-Keccak slot derivation.
///
/// Storage layout (important for verification specs):
///   slot 0  mapping(address => uint256)                      balances
///   slot 1  mapping(address => mapping(address => uint256))  allowances
///   slot 2  uint256                                          totalSupply
///   slot 3  address                                          admin
contract Allowance {
    mapping(address => uint256) public balances;
    mapping(address => mapping(address => uint256)) public allowances;
    uint256 public totalSupply;
    address public admin;

    error NotAdmin();
    error InsufficientBalance();
    error InsufficientAllowance();
    error ZeroAmount();

    constructor() {
        admin = msg.sender;
    }

    /// @notice Admin mints new tokens directly to an address.
    function mint(address to, uint256 amount) external {
        if (msg.sender != admin) revert NotAdmin();
        if (amount == 0)         revert ZeroAmount();
        balances[to] += amount;
        totalSupply  += amount;
    }

    /// @notice Caller sets the spending allowance for `spender`.
    /// Setting amount to zero effectively revokes the allowance.
    function approve(address spender, uint256 amount) external {
        allowances[msg.sender][spender] = amount;
    }

    /// @notice Transfer tokens on behalf of `from` using a prior allowance.
    /// Consumes exactly `amount` from the allowance and the sender's balance.
    function transferFrom(address from, address to, uint256 amount) external {
        if (amount == 0)                         revert ZeroAmount();
        if (balances[from] < amount)             revert InsufficientBalance();
        if (allowances[from][msg.sender] < amount) revert InsufficientAllowance();
        allowances[from][msg.sender] -= amount;
        balances[from] -= amount;
        balances[to]   += amount;
    }
}
