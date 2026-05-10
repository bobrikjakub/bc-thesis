// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Token {
    address public owner;
    mapping(address => uint256) public balanceOf;

    error NotOwner();

    constructor() {
        owner = msg.sender;
    }

    function mint(address to, uint256 amt) external {
        if (msg.sender != owner) revert NotOwner();
        balanceOf[to] += amt;
    }
}
