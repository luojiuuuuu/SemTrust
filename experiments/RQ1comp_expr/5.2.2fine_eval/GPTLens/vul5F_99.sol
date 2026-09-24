[
    {
        "function_name": "Collect",
        "vulnerability": "Reentrancy",
        "criticism": "The reasoning is correct that the Collect function is vulnerable to reentrancy attack. An attacker can drain the contract's balance beyond what is intended by calling the function multiple times before the balance is updated. The severity of this vulnerability is high because it can result in a significant loss of funds. The profitability is moderate because an attacker can potentially profit from draining the contract's balance.",
        "correctness": 9,
        "severity": 8,
        "profitability": 6,
        "reason": "The Collect function is vulnerable to reentrancy attack. An attacker can create a fallback function in a separate contract that can call the Collect function multiple times before the balance is updated. This allows the attacker to drain the contract's balance beyond what is intended.",
        "code": "function Collect(uint _am) public payable { var acc = Acc[msg.sender]; if( acc.balance>=MinSum && acc.balance>=_am && now>acc.unlockTime) { if(msg.sender.call.value(_am)()) { acc.balance-=_am; LogFile.AddMessage(msg.sender,_am,\"Collect\"); } } }",
        "file_name": "vul5F_99.sol",
        "final_score": 8.0
    },
    {
        "function_name": "AddMessage",
        "vulnerability": "Unbounded Array",
        "criticism": "The reasoning is correct that the AddMessage function is vulnerable to unbounded array growth. As the History array grows indefinitely with each call to AddMessage, it can lead to out-of-gas errors and denial of service attacks by consuming all available gas in a transaction. The severity of this vulnerability is high because it can result in denial of service attacks. The profitability is low because an external attacker cannot profit directly from this vulnerability.",
        "correctness": 9,
        "severity": 8,
        "profitability": 2,
        "reason": "The AddMessage function is vulnerable to unbounded array growth. As History array grows indefinitely with each call to AddMessage, it can eventually lead to out-of-gas errors and denial of service attacks by consuming all available gas in a transaction.",
        "code": "function AddMessage(address _adr,uint _val,string _data) public { LastMsg.Sender = _adr; LastMsg.Time = now; LastMsg.Val = _val; LastMsg.Data = _data; History.push(LastMsg); }",
        "file_name": "vul5F_99.sol",
        "final_score": 7.0
    },
    {
        "function_name": "Put",
        "vulnerability": "Integer Overflow",
        "criticism": "The reasoning is correct that the Put function is vulnerable to integer overflow. If a large value of msg.value is sent to the function, it can cause an overflow in the acc.balance calculation, leading to unexpected behavior or loss of funds. The severity of this vulnerability is moderate because it can result in loss of funds. The profitability is low because an external attacker cannot profit directly from this vulnerability.",
        "correctness": 9,
        "severity": 5,
        "profitability": 2,
        "reason": "The Put function is vulnerable to integer overflow. If a large value of msg.value is sent to the function, it can cause an overflow in the acc.balance calculation which can result in unexpected behavior or loss of funds.",
        "code": "function Put(uint _unlockTime) public payable { var acc = Acc[msg.sender]; acc.balance += msg.value; acc.unlockTime = _unlockTime>now?_unlockTime:now; LogFile.AddMessage(msg.sender,msg.value,\"Put\"); }",
        "file_name": "vul5F_99.sol",
        "final_score": 6.25
    }
]