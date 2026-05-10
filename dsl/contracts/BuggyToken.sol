// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract BuggyToken {
    address public owner;
    mapping(address => uint256) public bal;

    constructor() {
        owner = msg.sender;
    }

    // BUG: zlá kontrola - porovnáva "to" namiesto msg.sender
    function mint(address to, uint256 amt) external {
        require(to == owner, "not owner"); // malo byť: require(msg.sender == owner)
        bal[to] += amt;
    }
}