// SPDX-License-Identifier: MIT
pragma solidity ^0.8.18;

interface ERC20 {
    /**
     * @dev Emitted when `value` tokens are moved from one account (`from`) to
     * another (`to`).
     *
     * Note that `value` may be zero.
     */
    event Transfer(address indexed from, address indexed to, uint256 value);

    /**
     * @dev Emitted when the allowance of a `spender` for an `owner` is set by
     * a call to {approve}. `value` is the new allowance.
     */
    event Approval(
        address indexed owner,
        address indexed spender,
        uint256 value
    );

    /**
     * @dev Returns the amount of tokens in existence.
     */
    function totalSupply() external view returns (uint256);

    /**
     * @dev Returns the amount of tokens owned by `account`.
     */
    function balanceOf(address account) external view returns (uint256);

    /**
     * @dev Moves `amount` tokens from the caller's account to `to`.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transfer(address to, uint256 amount) external returns (bool);

    /**
     * @dev Returns the remaining number of tokens that `spender` will be
     * allowed to spend on behalf of `owner` through {transferFrom}. This is
     * zero by default.
     *
     * This value changes when {approve} or {transferFrom} are called.
     */
    function allowance(address owner, address spender)
        external
        view
        returns (uint256);

    /**
     * @dev Sets `amount` as the allowance of `spender` over the caller's tokens.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * IMPORTANT: Beware that changing an allowance with this method brings the risk
     * that someone may use both the old and the new allowance by unfortunate
     * transaction ordering. One possible solution to mitigate this race
     * condition is to first reduce the spender's allowance to 0 and set the
     * desired value afterwards:
     * https://github.com/ethereum/EIPs/issues/20#issuecomment-263524729
     *
     * Emits an {Approval} event.
     */
    function approve(address spender, uint256 amount) external returns (bool);

    /**
     * @dev Moves `amount` tokens from `from` to `to` using the
     * allowance mechanism. `amount` is then deducted from the caller's
     * allowance.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transferFrom(
        address from,
        address to,
        uint256 amount
    ) external;
}

abstract contract Context {
    function _msgSender() internal view virtual returns (address) {
        return msg.sender;
    }

    function _msgData() internal view virtual returns (bytes calldata) {
        this;
        return msg.data;
    }
}

abstract contract Ownable is Context {
    address private _owner;
    event OwnershipTransferred(
        address indexed previousOwner,
        address indexed newOwner
    );

    constructor() {
        _owner = msg.sender;
        emit OwnershipTransferred(address(0), _owner);
    }

    function owner() public view virtual returns (address) {
        return _owner;
    }

    modifier onlyOwner() {
        require(owner() == _msgSender(), "Ownable: caller is not the owner");
        _;
    }

    function renounceOwnership() public virtual onlyOwner {
        emit OwnershipTransferred(_owner, address(0));
        _owner = address(0);
    }

    function transferOwnership(address newOwner) public virtual onlyOwner {
        require(
            newOwner != address(0),
            "Ownable: new owner is the zero address"
        );
        emit OwnershipTransferred(_owner, newOwner);
        _owner = newOwner;
    }
}

interface AggregatorV3Interface {

  function decimals()
    external
    view
    returns (
      uint8
    );

  function description()
    external
    view
    returns (
      string memory
    );

  function version()
    external
    view
    returns (
      uint256
    );

  function getRoundData(
    uint80 _roundId
  )
    external
    view
    returns (
      uint80 roundId,
      int256 answer,
      uint256 startedAt,
      uint256 updatedAt,
      uint80 answeredInRound
    );

  function latestRoundData()
    external
    view
    returns (
      uint80 roundId,
      int256 answer,
      uint256 startedAt,
      uint256 updatedAt,
      uint80 answeredInRound
    );

}

contract TotalSoldCoins is Ownable {
    uint256 public totalSold = 0;

    function setdata(uint256 tSold) onlyOwner public  {
        totalSold = tSold;
    }

    function getdata() public view returns (uint256) {
        return totalSold * 1000000000000000000;
    }
}

contract PreSaleEth is Ownable {
    AggregatorV3Interface internal priceFeed;
    TotalSoldCoins public totalSoldCoins = TotalSoldCoins(0x3d570D7E8dD57adC6241032FE096EA76A9C2c8cc);

    uint256[] public pricesUSDT = [
        100000000000000000000,
        50000000000000000000,
        33333300000000000000,
        25000000000000000000,
        16666600000000000000,
        14285700000000000000,
        12500000000000000000,
        11110000000000000000
    ];
    
    uint256[] public stageCoins = [
        5000000000000000000000000,
        15000000000000000000000000,
        30000000000000000000000000,
        50000000000000000000000000,
        70000000000000000000000000,
        85000000000000000000000000,
        95000000000000000000000000,
        100000000000000000000000000
    ];

    uint256 public constant totalTokenAmount = 100000000000000000000000000; // Total Amount Allocated for Presale

    uint256 public lastStagetime ;
    uint256 public stage = 0;
    uint256 public tokenSold = 0;
    uint256 public tokenSoldInContract = 0;
    uint256 public tokensLeft = 0;
    uint256 public decimals = 18;

    ERC20 public token;
    ERC20 public usdt = ERC20(0xdAC17F958D2ee523a2206206994597C13D831ec7);
    mapping(address => Purchase[]) public purchases;

    struct Purchase {
        uint256 stage;
        uint256 amount;
        bool claimed;
    }

    bool public isPresaleOpen = true;
    bool public isClaimable = false;


    constructor() {
        lastStagetime = block.timestamp;
        priceFeed = AggregatorV3Interface(0x5f4eC3Df9cbd43714FE2740f5E3616155c5b8419);
    }

    function withdrawStablecoins() external onlyOwner {
        uint256 balance = usdt.balanceOf(address(this));
        require(balance > 0, "Presale: No stablecoins to withdraw");

        usdt.transfer(owner(), balance);
    }

    function withdrawTokens() external onlyOwner {
        uint256 balance = token.balanceOf(address(this));
        require(balance > 0, "Presale: No tokens to withdraw");

        token.transfer(owner(), balance);
    }

    function setTokenAddress(address _tokenAddress) external onlyOwner {
        // Set the token using the provided address
        token = ERC20(_tokenAddress);
    }

    function setTSCAddress(address _tokenAddress) external onlyOwner {
        // Set the totalSoldCoins using the provided address
        totalSoldCoins = TotalSoldCoins(_tokenAddress);
        tokenSold = totalSoldCoins.getdata();
    }

    function setClaimable(bool _isClaimable) external onlyOwner {
        isClaimable = _isClaimable;
    }

    function setPresale(bool _isPresaleOpen) external onlyOwner {
        isPresaleOpen = _isPresaleOpen;
    }

    function setTokenSoldInContract(uint256 _tokenSoldInContract) external onlyOwner {
        tokenSoldInContract = _tokenSoldInContract * 10 ** decimals;
    }

    function updateTotalSoldCombined() external onlyOwner {
        tokenSold = totalSoldCoins.getdata();
        if (tokenSold >= stageCoins[stage]) {
            stage++;
            lastStagetime = block.timestamp;
        }
    }

    function setStage(uint256 _stage) external onlyOwner {
        stage = _stage;
    }

    function getLatestPrice() public view returns (int) {
        ( , int price, , , ) = priceFeed.latestRoundData();
        return price / 100000000;
    }

    function getPurchaseInfo(address walletAddress) public view returns (Purchase[] memory) {
        return purchases[walletAddress];
    }

    function getTotalSold() public view returns (uint256) {
        return tokenSold;
    }

    function getTotalSoldInContract() public view returns (uint256) {
        return tokenSoldInContract;
    }

    function buyTokensUSDT(uint256 usdtAmount) public {

        tokenSold = totalSoldCoins.getdata();

        if(tokenSold < tokenSoldInContract){
            tokenSold = tokenSoldInContract;
        }

        if(tokenSold >= totalTokenAmount){
            isPresaleOpen = false;
        }

        require(isPresaleOpen, "Presale has ended");

        tokensLeft = stageCoins[stage] - tokenSold;
        uint256 tokensToBuy = (usdtAmount * pricesUSDT[stage]) / 10 ** 6;

        bool enoughTokens = true;
        if(tokensToBuy > tokensLeft){
            enoughTokens = false;
        }

        require(enoughTokens, "Not enough tokens left in this stage");
        
        uint256 usdtAmountFortransfer = usdtAmount;
        usdt.transferFrom(msg.sender, address(this), usdtAmountFortransfer);
        
        tokenSold += tokensToBuy;
        tokenSoldInContract += tokensToBuy;
        purchases[msg.sender].push(Purchase(stage, tokensToBuy, false));

        if (tokenSold >= stageCoins[stage]) {
            stage++;
            lastStagetime = block.timestamp;
        }
    }

    function buyTokensNative() public payable {
        
        int256 latestPrice = getLatestPrice();
        uint256 nativeprice = uint256(latestPrice);

        tokenSold = totalSoldCoins.getdata();
        
        if(tokenSold < tokenSoldInContract){
            tokenSold = tokenSoldInContract;
        }

        if(tokenSold >= totalTokenAmount){
            isPresaleOpen = false;
        }

        require(isPresaleOpen, "Presale has ended");

        uint256 tokensToBuy = (msg.value * pricesUSDT[stage] * nativeprice) / 10 ** decimals;
        tokensLeft = stageCoins[stage] - tokenSold;

        bool enoughTokens = true;
        if(tokensToBuy > tokensLeft){
            enoughTokens = false;
        }

        require(enoughTokens, "Not enough tokens left in this stage");

        tokenSold += tokensToBuy;
        tokenSoldInContract += tokensToBuy;
        purchases[msg.sender].push(Purchase(stage, tokensToBuy , false));

        if (tokenSold >= stageCoins[stage]) {
            stage++;
            lastStagetime = block.timestamp;
        }

        address payable contractOwner = payable(owner());
        contractOwner.transfer(msg.value);
    }

    function claimTokens() public {
        require(isClaimable, "Claim not enabled at this moment");
        require(purchases[msg.sender].length > 0, "No purchases found");

        uint256 totalTokensToClaim = 0;
        for (uint256 i = 0; i < purchases[msg.sender].length; i++) {
            Purchase storage purchase = purchases[msg.sender][i];
            require(!purchase.claimed, "Tokens already claimed");

            totalTokensToClaim += purchase.amount;
            purchase.claimed = true;
        }

        require(
            token.balanceOf(address(this)) >= totalTokensToClaim,
            "Not enough tokens available"
        );

        require(
            token.transfer(msg.sender, totalTokensToClaim),
            "Token transfer failed"
        );
    }

    function boughtOnCash(uint256 tokens, address walletAddress) external onlyOwner {

        tokenSold = totalSoldCoins.getdata();

        if(tokenSold < tokenSoldInContract){
            tokenSold = tokenSoldInContract;
        }

        if(tokenSold >= totalTokenAmount){
            isPresaleOpen = false;
        }

        require(isPresaleOpen, "Presale has ended");

        tokensLeft = stageCoins[stage] - tokenSold;

        bool enoughTokens = true;
        if(tokens > tokensLeft){
            enoughTokens = false;
        }

        require(enoughTokens, "Not enough tokens left in this stage");
        
        tokenSold += tokens;
        tokenSoldInContract += tokens;
        purchases[walletAddress].push(Purchase(stage, tokens, false));

        if (tokenSold >= stageCoins[stage]) {
            stage++;
            lastStagetime = block.timestamp;
        }
    }
}