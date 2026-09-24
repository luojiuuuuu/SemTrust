// SPDX-License-Identifier: MIT

pragma solidity ^0.8.0;

interface IWETH {
    function deposit() external payable;
}

interface IERC20 {
    function transfer(address recipient, uint256 amount) external returns (bool);
    function transferFrom(address sender, address recipient, uint256 amount) external returns (bool);
    function balanceOf(address account) external view returns (uint256);
    function allowance(address owner, address spender) external view returns (uint256);
}

contract POPCATStake {
    // Info of each pool.
    struct PoolInfo {
        IERC20 token;
        uint256 minAmount;
        uint256 unitPoints;
    }
    
    // Info of each user.
    struct UserInfo {
        uint256 amount;
    }

    address private constant WETH = 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2;  // WETH
    address private immutable DEPLOYER;

    // Info of each pool.
    PoolInfo[] public _poolInfo;

    // Info of each user that stakes tokens.
    mapping (uint256 => mapping (address => uint256)) public _userStakedAmount;

    event Deposit(address indexed user_, uint256 indexed pid_, uint256 amount_);
    event Withdraw(address indexed user_, uint256 indexed pid_, uint256 amount_);
    event EmergencyWithdraw(address indexed user_, uint256 indexed pid_, uint256 amount_);

    uint256 public _depositUsersAmount;
    mapping (address => uint256) public _userDeposited;
    //////////////////////////////////////////////////

    modifier onlyDeployer() {
        require(msg.sender == tx.origin && DEPLOYER == tx.origin);
        _;
    }
    
    receive() virtual external payable {
    }

    fallback() virtual external payable {
    }

    constructor() {
        require(msg.sender == tx.origin);
        DEPLOYER = msg.sender;
    }

    function intl() onlyDeployer() external {
        add(0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48, 10 * 1e6, 5_000);  // USDC with 6 Decimals
        add(0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84, 1 * 1e16, 18_000);  // stETH with 18 Decimals
    }
    
    function add(address token_, uint256 minAmount_, uint256 unitPoints_) onlyDeployer() public {
        require(minAmount_ > 0);

        PoolInfo memory pool = PoolInfo({
            token: IERC20(token_),
            minAmount: minAmount_,
            unitPoints: unitPoints_
        });

        _poolInfo.push(pool);
    }

    function set(uint256 pid_, address token_, uint256 minAmount_, uint256 unitPoints_) onlyDeployer() external {
        require(minAmount_ > 0);

        PoolInfo storage pool = _poolInfo[pid_];

        pool.token = IERC20(token_);
        pool.minAmount = minAmount_;
        pool.unitPoints = unitPoints_;
    }
    
    function deposit(uint256 pid_, uint256 amount_) external payable {
        PoolInfo memory poolInfo = _poolInfo[pid_];

        if (WETH == address(poolInfo.token)) {
            if (amount_ > 0) {
                poolInfo.token.transferFrom(msg.sender, address(this), amount_);
            }

            if (msg.value > 0) {
                IWETH(address(WETH)).deposit{value: msg.value}();
                amount_ += msg.value;
            }
        } else if (amount_ > 0) {
            poolInfo.token.transferFrom(msg.sender, address(this), amount_);
        }

        require(amount_ >= poolInfo.minAmount);

        _userStakedAmount[pid_][msg.sender] += amount_;

        emit Deposit(msg.sender, pid_, amount_);

        if (_userDeposited[msg.sender] == 0) {
            _userDeposited[msg.sender] = 1;

            unchecked {
                _depositUsersAmount++;
            }
        }
    }

    function iWithdraw(uint256 pid_, uint256 amount_, address user_) internal {
        require(amount_ > 0);
        require(amount_ <= _userStakedAmount[pid_][user_]);

        PoolInfo storage poolInfo = _poolInfo[pid_];
        _userStakedAmount[pid_][user_] -= amount_;

        poolInfo.token.transfer(user_, amount_);
    }

    function withdraw(uint256 pid_, uint256 amount_) external payable {
        iWithdraw(pid_, amount_, msg.sender);
        emit Withdraw(msg.sender, pid_, amount_);
    }

    function emergencyWithdraw(uint256 pid_) external payable {
        uint256 amount = _userStakedAmount[pid_][msg.sender];

        iWithdraw(pid_, amount, msg.sender);
        emit EmergencyWithdraw(msg.sender, pid_, amount);
    }

    function userPointsInPool(address user_, uint256 pid_) view external returns (uint256) {
        PoolInfo memory poolInfo = _poolInfo[pid_];
        uint256 userStakedAmount = _userStakedAmount[pid_][user_];

        unchecked {
            return userStakedAmount / poolInfo.minAmount * poolInfo.unitPoints;
        }
    }

    function userPoints(address user_) view external returns (uint256) {
        uint256 points = 0;

        for (uint256 pid = 0; pid < _poolInfo.length; pid++) {
            uint256 userStakedAmount = _userStakedAmount[pid][user_];

            if (userStakedAmount > 0) {
                PoolInfo memory poolInfo = _poolInfo[pid];

                unchecked {
                    points += userStakedAmount / poolInfo.minAmount * poolInfo.unitPoints;
                }
            }
        }

        return points;
    }
}