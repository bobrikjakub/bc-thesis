// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IRewardToken {
    function mint(address to, uint256 amount) external;
}

/// Stake-based reward pool: the owner allocates stakes to users; users redeem
/// their stake for freshly minted reward tokens via claimReward.
///
/// Cross-contract call chain:
///   USER -> RewardPool.claimReward(amount)
///               └─> RewardToken.mint(USER, amount)   [POOL must be RewardToken.owner]
///
/// Storage layout:
///   slot 0  address                      rewardToken
///   slot 1  mapping(address => uint256)  stakes
///   slot 2  address                      owner
contract RewardPool {
    address public rewardToken;
    mapping(address => uint256) public stakes;
    address public owner;

    error NotOwner();
    error ZeroAmount();
    error InsufficientStake();

    constructor(address tokenAddr) {
        rewardToken = tokenAddr;
        owner       = msg.sender;
    }

    /// Owner assigns stake credit to a user.
    function addStake(address user, uint256 amount) external {
        if (msg.sender != owner) revert NotOwner();
        if (amount == 0)         revert ZeroAmount();
        stakes[user] += amount;
    }

    /// User redeems stake credit for reward tokens (1:1).
    /// Reduces stakes[caller] by amount, then mints amount tokens to caller.
    function claimReward(uint256 amount) external {
        if (amount == 0)                 revert ZeroAmount();
        if (stakes[msg.sender] < amount) revert InsufficientStake();
        stakes[msg.sender] -= amount;
        IRewardToken(rewardToken).mint(msg.sender, amount);
    }
}
