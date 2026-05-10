// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Simple escrow-style contract:
///         - each user can assign balances to many beneficiaries
///         - cancel() reduces that obligation
contract SimpleEscrow {
    // slot 0: nested mapping
    mapping(address => mapping(address => uint256)) public escrows;

    event EscrowCreated(
        address indexed from,
        address indexed to,
        uint256 amount
    );
    event EscrowCancelled(
        address indexed from,
        address indexed to,
        uint256 amount
    );

    function deposit(address beneficiary, uint256 amount) external {
        require(amount > 0, "zero amount");
        escrows[msg.sender][beneficiary] += amount;
        emit EscrowCreated(msg.sender, beneficiary, amount);
    }

    function cancel(address beneficiary, uint256 amount) external {
        uint256 bal = escrows[msg.sender][beneficiary];
        require(bal >= amount, "insufficient");
        unchecked {
            escrows[msg.sender][beneficiary] = bal - amount;
        }
        emit EscrowCancelled(msg.sender, beneficiary, amount);
    }
}
