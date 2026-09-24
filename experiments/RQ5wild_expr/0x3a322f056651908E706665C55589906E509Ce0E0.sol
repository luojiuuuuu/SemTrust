// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IERC20 {
    function totalSupply() external view returns (uint256);
    function balanceOf(address account) external view returns (uint256);
    function transfer(address recipient, uint256 amount) external returns (bool);
    function allowance(address owner, address spender) external view returns (uint256);
    function approve(address spender, uint256 amount) external returns (bool);
    function transferFrom(address sender, address recipient, uint256 amount) external returns (bool);

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
}

contract JerryuanaToken is IERC20 {
    string public constant name = "Jerryuana";
    string public constant symbol = "JRYJ";
    uint8 public constant decimals = 18;
    string public constant logoURL = "https://jerryuana.com/wp-content/uploads/2024/05/Jerry-Logo-no-bg.png"; // Logo URL for reference

    uint256 private _totalSupply = 1 * 10**9 * 10**uint256(decimals); // Total supply of 1 billion tokens
    mapping(address => uint256) private _balances;
    mapping(address => mapping(address => uint256)) private _allowances;
    mapping(address => uint256) private _lastPurchasedAt;
    mapping(address => bool) public exemptedWallets;

    address public taxWallet = 0xd4077D48FA30FB725065Fea87F86e61E54B52e8B;

    constructor() {
        _balances[msg.sender] = _totalSupply;
        emit Transfer(address(0), msg.sender, _totalSupply);
        exemptedWallets[taxWallet] = true;
        exemptedWallets[0x2E3a98aEeE77842cf81b4d639db6EA919C5C7C9c] = true; //F_Dev Wallet
        exemptedWallets[0x6A5caf1C6a3a4F410F0e733530544E49AE50b233] = true; //F_Ac1
        exemptedWallets[0xe35e1f12A4BC2F38DdA7775176AE094611c8CDb2] = true; //F_AC2
        exemptedWallets[0xBc31fCBd9b7aB18Ff423A7D354476f5F578f12a7] = true ;//F_AC3
        exemptedWallets[0xaA0fA201F2A5499a960267f9d1DA7Abe424c9700] = true ;//F_TrustWallet1
        exemptedWallets[0x8F6a5E44c3A1eE590555029EB58619BD4052f66E] = true ;//F_TrustWallet2
        exemptedWallets[0x13b327B306CbdF78F12f6C91b5501CC4f95C6bd3] = true ;//Haseeb_Wallet1
        exemptedWallets[0x7B78A48830Aa322cFD3E028a7DB477C7E0CEFdB7] = true ;//Haseeb_Wallet2
        exemptedWallets[0xcd83f7e2B5b93b51D7309aDE55F5eff3B4DD7FBe] = true ;//Haseeb_Wallet3
        exemptedWallets[0x1cAFbee99e14C0765c4DBCC8E719a1869B75b659] = true ;//Faraz_Wallet1
        exemptedWallets[0xdc754691c4693DDEE092894f4d62108be7d6bD3F] = true ;//Faraz_Wallet2
        exemptedWallets[0xDbc6097a7994933a49C79B3D4FFb29587C7b6411] = true ;//Faraz_Wallet3
        exemptedWallets[0x39461E25C7F1EC4b608F432c2A4AF41F5d5C6aa1] = true ;//Waqas/Faraz_Wallet
        exemptedWallets[0x707458A42719DC42fC7191B8b4c3234fCD6d47Af] = true ;//Farman_Wallet
        
    }

    function totalSupply() public view override returns (uint256) {
        return _totalSupply;
    }

    function balanceOf(address account) public view override returns (uint256) {
        return _balances[account];
    }

    function transfer(address recipient, uint256 amount) public override returns (bool) {
        if (!exemptedWallets[msg.sender]) {
            require(block.timestamp >= _lastPurchasedAt[msg.sender] + 72 hours, "Cannot transfer within 72 hours of purchase");
        }
        return _executeTransfer(msg.sender, recipient, amount);
    }

    function allowance(address owner, address spender) public view override returns (uint256) {
        return _allowances[owner][spender];
    }

    function approve(address spender, uint256 amount) public override returns (bool) {
        _allowances[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transferFrom(address sender, address recipient, uint256 amount) public override returns (bool) {
        if (!exemptedWallets[sender]) {
            require(block.timestamp >= _lastPurchasedAt[sender] + 72 hours, "Cannot transfer within 72 hours of purchase");
        }
        _allowances[sender][msg.sender] -= amount;
        return _executeTransfer(sender, recipient, amount);
    }

    function _executeTransfer(address sender, address recipient, uint256 amount) private returns (bool) {
        uint256 taxAmount = amount * 15 / 100;
        uint256 burnAmount = amount * 5 / 1000;  // Burn rate 0.05%
        uint256 netAmount = amount - taxAmount - burnAmount;

        require(netAmount + taxAmount + burnAmount == amount, "Sum of amounts doesn't match the original");

        _balances[sender] -= amount;
        _balances[recipient] += netAmount;
        _balances[taxWallet] += taxAmount;
        _totalSupply -= burnAmount;

        if (!exemptedWallets[recipient]) {
            _lastPurchasedAt[recipient] = block.timestamp;
        }

        emit Transfer(sender, recipient, netAmount);
        emit Transfer(sender, taxWallet, taxAmount);
        emit Transfer(sender, address(0), burnAmount);

        return true;
    }
}