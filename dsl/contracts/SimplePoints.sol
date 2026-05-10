// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Owner-managed points ledger with peer-to-peer transfer.
///
/// Storage layout (important for verification specs):
///   slot 0  mapping(address => uint256)  points
///   slot 1  uint256                      totalPoints
///   slot 2  address                      owner
contract SimplePoints {
    mapping(address => uint256) public points;
    uint256 public totalPoints;
    address public owner;

    error NotOwner();
    error InsufficientPoints();
    error ZeroAmount();

    constructor() {
        owner = msg.sender;
    }

    /// @notice Owner increases a recipient's points balance.
    function mint(address to, uint256 amount) external {
        if (msg.sender != owner) revert NotOwner();
        if (amount == 0) revert ZeroAmount();
        points[to] += amount;
        totalPoints += amount;
    }

    /// @notice Owner decreases a holder's points balance.
    function burn(address from, uint256 amount) external {
        if (msg.sender != owner) revert NotOwner();
        if (points[from] < amount) revert InsufficientPoints();
        points[from] -= amount;
        totalPoints -= amount;
    }

    /// @notice Caller transfers their own points to another address.
    function transfer(address to, uint256 amount) external {
        if (points[msg.sender] < amount) revert InsufficientPoints();
        points[msg.sender] -= amount;
        points[to] += amount;
    }
}
