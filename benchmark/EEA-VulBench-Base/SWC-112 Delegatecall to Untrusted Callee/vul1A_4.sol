pragma solidity ^0.4.13;

contract ERC20 {
    function balanceOf(address who) constant returns (uint);
    function allowance(address owner, address spender) constant returns (uint);
    function transfer(address to, uint value) returns (bool ok);
    function transferFrom(address from, address to, uint value) returns (bool ok);
    function approve(address spender, uint value) returns (bool ok);
    event Transfer(address indexed from, address indexed to, uint value);
    event Approval(address indexed owner, address indexed spender, uint value);
}

// Safe math contract
contract SafeMath {
    function safeMul(uint a, uint b) internal returns (uint) {
        uint c = a * b;
        assert(a == 0 || c / a == b);
        return c;
    }

    function safeDiv(uint a, uint b) internal returns (uint) {
        assert(b > 0);
        uint c = a / b;
        assert(a == b * c + a % b);
        return c;
    }

    function safeSub(uint a, uint b) internal returns (uint) {
        assert(b <= a);
        return a - b;
    }

    function safeAdd(uint a, uint b) internal returns (uint) {
        uint c = a + b;
        assert(c >= a && c >= b);
        return c;
    }

    function max64(uint64 a, uint64 b) internal constant returns (uint64) {
        return a >= b ? a : b;
    }

    function min64(uint64 a, uint64 b) internal constant returns (uint64) {
        return a < b ? a : b;
    }

    function max256(uint256 a, uint256 b) internal constant returns (uint256) {
        return a >= b ? a : b;
    }

    function min256(uint256 a, uint256 b) internal constant returns (uint256) {
        return a < b ? a : b;
    }
}

contract StandardToken is ERC20, SafeMath {
    /* Token supply got increased and a new owner received these tokens */
    event Minted(address receiver, uint amount);

    /* Actual balances of token holders */
    mapping(address => uint) balances;

    /* approve() allowances */
    mapping(address => mapping(address => uint)) allowed;

    /* Interface declaration */
    function isToken() public constant returns (bool Yes) {
        return true;
    }

    function transfer(address _to, uint _value) returns (bool success) {
        balances[msg.sender] = safeSub(balances[msg.sender], _value);
        balances[_to] = safeAdd(balances[_to], _value);
        Transfer(msg.sender, _to, _value);
        return true;
    }

    function transferFrom(address _from, address _to, uint _value) returns (bool success) {
        uint _allowance = allowed[_from][msg.sender];
        balances[_to] = safeAdd(balances[_to], _value);
        balances[_from] = safeSub(balances[_from], _value);
        allowed[_from][msg.sender] = safeSub(_allowance, _value);
        Transfer(_from, _to, _value);
        return true;
    }

    function balanceOf(address _address) constant returns (uint balance) {
        return balances[_address];
    }

    function approve(address _spender, uint _value) returns (bool success) {
        // To change the approve amount you first have to reduce the addresses`
        // allowance to zero by calling `approve(_spender, 0)` if it is not
        // already 0 to mitigate the race condition described here:
        // https://github.com/ethereum/EIPs/issues/20#issuecomment-263524729
        require((_value == 0) || (allowed[msg.sender][_spender] == 0));
        allowed[msg.sender][_spender] = _value;
        Approval(msg.sender, _spender, _value);
        return true;
    }

    function allowance(address _owner, address _spender) constant returns (uint remaining) {
        return allowed[_owner][_spender];
    }

    // mitigate short address attack
    modifier onlyPayloadSize(uint numWords) {
        assert(msg.data.length == numWords * 32 + 4);
        _;
    }
}

contract CBToken is StandardToken {
    string public name = "CryptoBazar Token";
    string public symbol = "CBT";
    uint8 public decimals = 4;
    uint public totalSupply = 1000000000 * (10 ** uint(decimals)); // Total supply
    uint public sellPrice = 1000000000000000 wei; // Tokens are sold for this price

    // Upgradable contract address
    address public delegateContract;
    bool public contractUpgradable = false;
    address[] public previousDelegates;

    // Addresses that are allowed to transfer tokens
    mapping(address => bool) public allowedTransfer;

    // Bonuses for selected addresses
    mapping(address => uint) public specialBonus;

    // Technical variables to store states
    bool public TransferAllowed = true; // Token transfers are allowed
    bool public SalePaused = false; // Whether the sale is now suspended
    uint public currentBonus = 0; // Current bonus to tokens purchases

    // Technical variables to store statistical data
    uint public StatsEthereumRaised = 0 wei; // Total Ethereum raised
    uint public StatsSold = 0; // Sold tokens amount
    uint public StatsMinted = 0; // Minted tokens amount
    uint public StatsTotal = 0; // Overall tokens amount

    // Event logs
    event Buy(address indexed sender, uint eth, uint tokens, uint bonus); // Tokens purchased
    event Mint(address indexed from, uint tokens); // This notifies clients about the amount minted
    event Burn(address indexed from, uint tokens); // This notifies clients about the amount burnt
    event PriceChanged(string _text, uint _tokenPrice); // Manual token price
    event BonusChanged(string _text, uint _percent); // Sale bonus percent for each purchase
    event DelegateChanged(address oldAddress, address newAddress); // Delegatecall contract address changed

    address public owner = 0x0; // Admin actions
    address public minter = 0x0; // Minter tokens
    address public wallet = 0x0; // Wallet to receive ETH

    function CBToken(address _owner, address _minter, address _wallet) payable {
        owner = _owner;
        minter = _minter;
        wallet = _wallet;
        balances[owner] = 0;
        balances[minter] = 0;
        balances[wallet] = 0;
        allowedTransfer[owner] = true;
        allowedTransfer[minter] = true;
        allowedTransfer[wallet] = true;
    }

    modifier onlyOwner() {
        require(msg.sender == owner);
        _;
    }

    modifier onlyMinter() {
        require(msg.sender == minter);
        _;
    }

    // Transaction received - run the purchase function
    function() payable {
        buy();
    }

    // See the current token price in wei (https://etherconverter.online to convert to other units, such as ETH)
    function price() constant returns (uint) {
        return sellPrice;
    }

    // Enable or disable contract upgradability
    function changeContractUpgradability(bool _contractUpgradable) external onlyOwner {
        contractUpgradable = _contractUpgradable;
    }

    // Change delegatecall upgradable contract address
    function changeDelegate(address _newDelegate) external returns (bool) {
        require(msg.sender == owner || msg.sender == minter);
        if (_newDelegate != delegateContract) {
            previousDelegates.push(delegateContract);
            var oldDelegate = delegateContract;
            delegateContract = _newDelegate;
            DelegateChanged(oldDelegate, _newDelegate);
            return true;
        }
        return false;
    }

    // Delegatecall functions forwarded to upgradable contract
    function functionOne(uint256 _valueOne, uint256 _valueTwo, uint256 _valueThree, uint256 _valueFour) onlyPayloadSize(4) returns (bool ok) {
        require(contractUpgradable); // Upgradability should be enabled
        return delegateContract.delegatecall(bytes4(sha3("functionOne(uint256,uint256,uint256,uint256)")), _valueOne, _valueTwo, _valueThree, _valueFour);
    }

    function functionTwo(uint256 _valueOne, uint256 _valueTwo, uint256 _valueThree, uint256 _valueFour) onlyPayloadSize(4) returns (bool ok) {
        require(contractUpgradable); // Upgradability should be enabled
        return delegateContract.delegatecall(bytes4(sha3("functionTwo(uint256,uint256,uint256,uint256)")), _valueOne, _valueTwo, _valueThree, _valueFour);
    }

    function functionThree(uint256 _valueOne, uint256 _valueTwo, uint256 _valueThree, uint256 _valueFour) onlyPayloadSize(4) returns (bool ok) {
        require(contractUpgradable); // Upgradability should be enabled
        return delegateContract.delegatecall(bytes4(sha3("functionThree(uint256,uint256,uint256,uint256)")), _valueOne, _valueTwo, _valueThree, _valueFour);
    }

    function functionFour(uint256 _valueOne, uint256 _valueTwo, uint256 _valueThree, uint256 _valueFour) onlyPayloadSize(4) returns (bool ok) {
        require(contractUpgradable); // Upgradability should be enabled
        return delegateContract.delegatecall(bytes4(sha3("functionFour(uint256,uint256,uint256,uint256)")), _valueOne, _valueTwo, _valueThree, _valueFour);
    }

    // Adjust token sale price (to avoid market manipulation)
    function adjustPrice(uint _tokenPrice) external onlyOwner {
        sellPrice = _tokenPrice;
        PriceChanged("New price is ", _tokenPrice);
    }

    // Tokens purchased, internal functions
    function buy() payable {
        require(!SalePaused); // Ensure the sale is not suspended

        uint tokens = safeDiv(safeMul(msg.value, (10 ** uint(decimals))), sellPrice); // Convert ETH to tokens

        tokens = safeAdd(tokens, safeDiv(safeMul(tokens, safeAdd(currentBonus, specialBonus[msg.sender])), 100)); // Add purchase bonus

        require(balances[minter] >= tokens); // Ensure there are enough tokens on minter balance

        balances[minter] = safeSub(balances[minter], tokens);
        balances[msg.sender] = safeAdd(balances[msg.sender], tokens);

        wallet.transfer(msg.value); // Send funds to the wallet

        StatsEthereumRaised = safeAdd(StatsEthereumRaised, msg.value); // Update stats
        StatsSold = safeAdd(StatsSold, tokens);

        Buy(msg.sender, msg.value, tokens, safeAdd(currentBonus, specialBonus[msg.sender])); // Event log
    }

    // Admin transfers token from one account to another (to allow pooling of funds)
    function adminTransfer(address _from, address _to, uint _value) external onlyOwner returns (bool success) {
        balances[_to] = safeAdd(balances[_to], _value);
        balances[_from] = safeSub(balances[_from], _value);
        Transfer(_from, _to, _value);
        return true;
    }

    // Admin suspends token sale
    function suspendSale() external onlyOwner {
        SalePaused = true;
    }

    // Admin resumes token sale
    function resumeSale() external onlyOwner {
        SalePaused = false;
    }

    // Mint new tokens
    function mint(uint _amount) external onlyMinter {
        balances[minter] = safeAdd(balances[minter], _amount);
        totalSupply = safeAdd(totalSupply, _amount);
        StatsMinted = safeAdd(StatsMinted, _amount);
        Mint(minter, _amount);
    }

    // Burn tokens
    function burn(uint _amount) external onlyMinter {
        require(balances[minter] >= _amount);
        balances[minter] = safeSub(balances[minter], _amount);
        totalSupply = safeSub(totalSupply, _amount);
        Burn(minter, _amount);
    }

    // Manually adjust bonus (in percent)
    function adjustBonus(uint _bonus) external onlyOwner {
        currentBonus = _bonus;
        BonusChanged("New bonus percent is ", _bonus);
    }

    // Add special bonuses
    function addBonus(address _user, uint _percent) external onlyOwner {
        specialBonus[_user] = _percent;
    }

    // Remove special bonuses
    function removeBonus(address _user) external onlyOwner {
        specialBonus[_user] = 0;
    }

    // Kill contract
    function kill() external onlyOwner {
        selfdestruct(owner);
    }
}
