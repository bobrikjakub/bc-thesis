// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Interface for the mint function of SimplePoints.
interface IPoints {
    function mint(address to, uint256 amount) external;
}

/// @notice Trusted intermediary that calls SimplePoints.mint on behalf of an admin.
///
/// Demonstrates a cross-contract call pattern: the owner of this contract
/// can airdrop points to any recipient by delegating through the IPoints interface.
/// For the airdrop to succeed, this contract must be the owner of the SimplePoints
/// instance (i.e. SimplePoints.owner == address(this)).
///
/// Storage layout (important for verification specs):
///   slot 0  address  owner  — address authorised to call airdrop()
///   slot 1  address  points — address of the IPoints (SimplePoints) contract
contract PointsAirdrop {
    address public owner;
    IPoints public points;

    error NotOwner();
    error ZeroAmount();

    constructor(address pointsContract) {
        owner  = msg.sender;
        points = IPoints(pointsContract);
    }

    /// @notice Mint `amount` points to `recipient` via the linked IPoints contract.
    function airdrop(address recipient, uint256 amount) external {
        if (msg.sender != owner) revert NotOwner();
        if (amount == 0)         revert ZeroAmount();
        points.mint(recipient, amount);
    }

    /// @notice Transfer ownership of this contract.
    function transferOwnership(address newOwner) external {
        if (msg.sender != owner) revert NotOwner();
        owner = newOwner;
    }
}
