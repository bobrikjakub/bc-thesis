// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IEscrowToken {
    function mint(address to, uint256 amount) external;
}

/// Token escrow whose release function contains a wrong-recipient bug.
///
/// The intended behaviour: admin calls release(beneficiary, amount) and
/// beneficiary receives freshly minted tokens.  Due to a coding mistake the
/// contract passes msg.sender (the admin) instead of beneficiary to mint,
/// so the admin always receives the tokens regardless of the stated beneficiary.
///
/// BUG: IEscrowToken(escrowToken).mint(msg.sender, amount)
///      should be: .mint(beneficiary, amount)
///
/// Storage layout:
///   slot 0  address  escrowToken
///   slot 1  address  admin
contract BuggyEscrow {
    address public escrowToken;
    address public admin;

    error NotAdmin();
    error ZeroAmount();

    constructor(address tokenAddr) {
        escrowToken = tokenAddr;
        admin       = msg.sender;
    }

    function release(address beneficiary, uint256 amount) external {
        if (msg.sender != admin) revert NotAdmin();
        if (amount == 0)         revert ZeroAmount();
        // BUG: should be mint(beneficiary, amount) — admin receives tokens instead
        IEscrowToken(escrowToken).mint(msg.sender, amount);
    }
}
