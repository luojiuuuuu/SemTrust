pragma solidity ^0.8.0;

contract SelfDestructionExample {
    address payable owner;

    modifier onlyOwner() {
        require(msg.sender == owner);
        _;
    }

    constructor() {
        owner = payable(msg.sender);
    }

    function destroy() public onlyOwner {
        selfdestruct(owner);
    }  
}
