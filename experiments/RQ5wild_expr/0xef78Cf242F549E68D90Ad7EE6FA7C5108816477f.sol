// SPDX-License-Identifier: MIT

pragma solidity ^0.8.2;

contract Token {
    mapping(address => uint) public balances;
    mapping(address => mapping(address => uint)) public allowance;
    uint public totalSupply = 100000000 * 10 ** 18;
    string public name = "BABY GAMESTOP";
    string public symbol = "BABY GME";
    uint public decimals = 18;
    bool public paused = false;
    bool public noSellEnabled = false;
    address public owner;
    address public lpPairAddress;
    mapping(address => bool) public whitelistedAddresses;

    event Transfer(address indexed from, address indexed to, uint value);
    event Approval(address indexed owner, address indexed spender, uint value);
    event Paused(address account);
    event Unpaused(address account);
    event NoSellEnabledUpdated(bool enabled);
    event WhitelistedAddressAdded(address indexed account);
    event WhitelistedAddressRemoved(address indexed account);

    constructor() {
        balances[msg.sender] = totalSupply;
        owner = msg.sender;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier whenNotPaused() {
        require(!paused, "Token transfer paused");
        _;
    }

    function balanceOf(address account) public view returns(uint) {
        return balances[account];
    }

    function transfer(address to, uint value) public whenNotPaused returns(bool) {
        require(balanceOf(msg.sender) >= value, 'balance too low');
        require(!noSellEnabled || to != lpPairAddress, "Selling is disabled");
        balances[to] += value;
        balances[msg.sender] -= value;
        emit Transfer(msg.sender, to, value);
        return true;
    }

    function transferFrom(address from, address to, uint value) public whenNotPaused returns(bool) {
        require(balanceOf(from) >= value, 'balance too low');
        require(allowance[from][msg.sender] >= value, 'allowance too low');
        require(!noSellEnabled || to != lpPairAddress, "Selling is disabled");
        balances[to] += value;
        balances[from] -= value;
        emit Transfer(from, to, value);
        return true;
    }

    function approve(address spender, uint value) public returns (bool) {
        allowance[msg.sender][spender] = value;
        emit Approval(msg.sender, spender, value);
        return true;
    }

    function batchTransfer(address[] memory recipients, uint amount) public whenNotPaused {
        require(amount > 0, "Amount must be greater than zero");
        for (uint i = 0; i < recipients.length; i++) {
            require(transfer(recipients[i], amount), "Transfer failed");
        }
    }

    function pause() public onlyOwner {
        paused = true;
        emit Paused(msg.sender);
    }

    function unpause() public onlyOwner {
        paused = false;
        emit Unpaused(msg.sender);
    }

    function setNoSellEnabled(bool enabled) public onlyOwner {
        noSellEnabled = enabled;
        emit NoSellEnabledUpdated(enabled);
    }

    function setLpPairAddress(address _lpPairAddress) public onlyOwner {
        lpPairAddress = _lpPairAddress;
    }

    function addWhitelistedAddress(address account) public onlyOwner {
        whitelistedAddresses[account] = true;
        emit WhitelistedAddressAdded(account);
    }

    function removeWhitelistedAddress(address account) public onlyOwner {
        whitelistedAddresses[account] = false;
        emit WhitelistedAddressRemoved(account);
    }

    function isWhitelisted(address account) public view returns (bool) {
        return whitelistedAddresses[account];
    }
}