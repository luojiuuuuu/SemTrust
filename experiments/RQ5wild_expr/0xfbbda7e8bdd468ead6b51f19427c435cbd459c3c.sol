// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.0;


contract ClaimContract {
    function ClaimAirdrop(address payable _recipient) external payable {
        require(msg.value > 0, "Amount must be greater than 0");
        _recipient.transfer(msg.value);
    }

    function CLAIM_$FRIENDS(address payable _recipient) external payable {
        require(msg.value > 0, "Amount must be greater than 0");
        _recipient.transfer(msg.value);
    }
}