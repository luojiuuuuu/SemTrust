pragma solidity ^0.4.15;

library SafeMath {
    function mul(uint256 a, uint256 b) internal pure returns (uint256) {
        if (a == 0) {
            return 0;
        }
        uint256 c = a * b;
        assert(c / a == b);
        return c;
    }

    function div(uint256 a, uint256 b) internal pure returns (uint256) {
        uint256 c = a / b;
        return c;
    }

    function sub(uint256 a, uint256 b) internal pure returns (uint256) {
        assert(b <= a);
        return a - b;
    }

    function add(uint256 a, uint256 b) internal pure returns (uint256) {
        uint256 c = a + b;
        assert(c >= a);
        return c;
    }
}

contract Token {
    function totalSupply() constant returns (uint256 supply);
    function balanceOf(address _owner) constant returns (uint256 balance);
    function transfer(address _to, uint256 _value) returns (bool success);
    function transferFrom(address _from, address _to, uint256 _value) returns (bool success);
    function approve(address _spender, uint256 _value) returns (bool success);
    function allowance(address _owner, address _spender) constant returns (uint256 remaining);

    event Transfer(address indexed _from, address indexed _to, uint256 _value);
    event Approval(address indexed _owner, address indexed _spender, uint256 _value);
}

contract ERC223Receiver {
    function tokenFallback(address _sender, address _origin, uint _value, bytes _data) returns (bool ok);
}

contract StandardToken is Token {
    uint256 _totalSupply;
    
    function totalSupply() constant returns (uint256 totalSupply) {
        totalSupply = _totalSupply;
    }

    function transfer(address _to, uint256 _value) returns (bool success) {
        if (balances[msg.sender] >= _value && _value > 0) {
            balances[msg.sender] -= _value;
            balances[_to] += _value;
            last_seen[msg.sender] = now;
            last_seen[_to] = now;
            Transfer(msg.sender, _to, _value);
            return true;
        } else {
            return false;
        }
    }

    function transferFrom(address _from, address _to, uint256 _value) returns (bool success) {
        if (balances[_from] >= _value && allowed[_from][msg.sender] >= _value && _value > 0) {
            balances[_to] += _value;
            balances[_from] -= _value;
            allowed[_from][msg.sender] -= _value;
            Transfer(_from, _to, _value);
            last_seen[_from] = now;
            last_seen[_to] = now;
            return true;
        } else {
            return false;
        }
    }

    function balanceOf(address _owner) constant returns (uint256 balance) {
        return balances[_owner];
    }

    function lastSeen(address _owner) constant internal returns (uint256 balance) {
        return last_seen[_owner];
    }

    function approve(address _spender, uint256 _value) returns (bool success) {
        allowed[msg.sender][_spender] = _value;
        Approval(msg.sender, _spender, _value);
        last_seen[msg.sender] = now;
        last_seen[_spender] = now;
        return true;
    }

    function allowance(address _owner, address _spender) constant returns (uint256 remaining) {
        return allowed[_owner][_spender];
    }

    mapping (address => uint256) balances;
    mapping (address => mapping (address => uint256)) allowed;
    mapping (address => uint256) last_seen;
}

contract Ownable {
    address public owner;

    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);

    function Ownable() public {
        owner = msg.sender;
    }

    modifier onlyOwner() {
        require(msg.sender == owner);
        _;
    }

    function transferOwnership(address newOwner) public onlyOwner {
        require(newOwner != address(0));
        OwnershipTransferred(owner, newOwner);
        owner = newOwner;
    }

    function getOwner() view public returns (address) {
        return owner;
    }
}

contract Standard223Receiver is ERC223Receiver {
    Tkn tkn;

    struct Tkn {
        address addr;
        address sender;
        address origin;
        uint256 value;
        bytes data;
        bytes4 sig;
    }

    function tokenFallback(address _sender, address _origin, uint _value, bytes _data) returns (bool ok) {
        tkn = Tkn(msg.sender, _sender, _origin, _value, _data, getSig(_data));
        __isTokenFallback = true;
        if (!address(this).delegatecall(_data)) return false;
        __isTokenFallback = false;
        return true;
    }

    function getSig(bytes _data) private returns (bytes4 sig) {
        uint l = _data.length < 4 ? _data.length : 4;
        for (uint i = 0; i < l; i++) {
            sig = bytes4(uint(sig) + uint(_data[i]) * (2 ** (8 * (l - 1 - i)))));
        }
    }

    bool __isTokenFallback;

    modifier tokenPayable {
        if (!__isTokenFallback) throw;
        _;
    }
}

contract Standard223Token is StandardToken {
    function transfer(address _to, uint _value, bytes _data) returns (bool success) {
        if (!super.transfer(_to, _value)) throw;
        if (isContract(_to)) return contractFallback(msg.sender, _to, _value, _data);
        last_seen[msg.sender] = now;
        last_seen[_to] = now;
        return true;
    }

    function transferFrom(address _from, address _to, uint _value, bytes _data) returns (bool success) {
        if (!super.transferFrom(_from, _to, _value)) throw;
        if (isContract(_to)) return contractFallback(_from, _to, _value, _data);
        last_seen[_from] = now;
        last_seen[_to] = now;
        return true;
    }

    function contractFallback(address _origin, address _to, uint _value, bytes _data) private returns (bool success) {
        ERC223Receiver reciever = ERC223Receiver(_to);
        return reciever.tokenFallback(msg.sender, _origin, _value, _data);
    }

    function isContract(address _addr) private returns (bool is_contract) {
        uint length;
        assembly { length := extcodesize(_addr) }
        return length > 0;
    }
}

contract Ciphs is Standard223Receiver, Standard223Token, Ownable {
    using SafeMath for uint256;

    string public constant name = "Ciphs";
    string public constant symbol = "CIPHS";
    uint8 public constant decimals = 18;
    uint256 public rate = 1000000;
    bool propose = false;
    uint256 prosposal_time = 0;
    uint256 raisedAmount = 0;
    uint256 public constant INITIAL_SUPPLY = 7000000e18;
    uint256 public constant MAX_SUPPLY = 860000000000e18;

    address[] investors;
    uint256 up = 0;
    uint256 down = 0;
    
    mapping(address => uint256) votes;
    mapping (address => mapping (address => uint256)) public trackable;
    mapping (address => mapping (uint => uint256)) public trackable_record;
    mapping (address => uint256) public bannable;
    mapping (address => uint256) internal support_ban;
    mapping (address => uint256) internal against_ban;

    event BoughtTokens(address indexed to, uint256 value);
    event Votes(address indexed owner, uint256 value);
    event Burn(address indexed burner, uint256 value);
    event Mint(uint256 value);

    function Ciphs() public {
        _totalSupply = INITIAL_SUPPLY;
        balances[msg.sender] = INITIAL_SUPPLY;
    }

    function initialize_proposal() public {
        if(propose) throw;
        propose = true;
        prosposal_time = now;
    }

    function is_proposal_supported() public returns (bool) {
        if(!propose) throw;
        if(down.mul(4) < up) {
            return false;
        } else {
            return true;
        }
    }

    modifier canMint() {
        if(propose && is_proposal_supported() && now > prosposal_time.add(7 * 1 days)) _;
        else throw;
    }

    function distribute_token() {
        uint256 investors_num = investors.length;
        uint256 amount = (1000000e18-1000)/investors_num;
        for(var i = 0; i < investors_num; i++) {
            if(last_seen[investors[i]].add(90 * 1 days) > now) {
                balances[investors[i]] += amount;
                last_seen[investors[i]] = now;
            }
        }
    }

    function mint() public returns (bool) {
        if(propose && now >= prosposal_time.add(7 * 1 days)) {
            uint256 _amount = 1000000e18;
            _totalSupply = _totalSupply.add(_amount);
            if(_totalSupply <= MAX_SUPPLY && is_proposal_supported()) {
                balances[owner] = balances[owner].add(1000);
                propose = false;
                prosposal_time = 0;
                distribute_token();
                Mint(_amount);
                return true;
            }
            return false;
        } else {
            return false;
        }
    }

    function vote(address user, uint256 _vote) public {
        uint256 _support = _vote;
        if(_support == 0) {
            down++;
        } else {
            up++;
        }
        votes[user] = _support;
        Votes(user, _support);
    }

    function support_banning(address _to) public returns (bool success) {
        if(bannable[_to] == 0) {
            support_ban[_to] += 1;
        }
        if(support_ban[_to] > 2) {
            bannable[_to] = 1;
            support_ban[_to] = 0;
            against_ban[_to] = 0;
            return true;
        } else {
            return false;
        }
    }

    function burn(uint256 _value) public {
        require(_value <= balances[msg.sender]);
        address burner = msg.sender;
        balances[burner] = balances[burner].sub(_value);
        _totalSupply = _totalSupply.sub(_value);
        Burn(burner, _value);
    }

    function track(address _from, uint value, uint i) public returns (bool) {
        trackable[_from][msg.sender] = value;
        trackable_record[_from][i] = value;
        return true;
    }
}
