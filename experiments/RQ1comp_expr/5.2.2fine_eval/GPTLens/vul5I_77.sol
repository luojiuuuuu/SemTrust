[
    {
        "function_name": "Collect",
        "vulnerability": "Reentrancy",
        "criticism": "The reasoning is correct that the Collect function is vulnerable to reentrancy attack. The attacker can call the Collect function multiple times recursively before the state is updated, allowing them to withdraw more funds than they have in their balance. The severity of this vulnerability is high because it can lead to significant financial loss. The profitability is moderate as an attacker can potentially profit from this vulnerability.",
        "correctness": 8,
        "severity": 8,
        "profitability": 6,
        "reason": "The Collect function is vulnerable to reentrancy attack. The vulnerable code allows an attacker to call the Collect function multiple times recursively before the state is updated, enabling them to withdraw more funds than they have in their balance.",
        "code": "function Collect(uint _am) public payable { var acc = Acc[msg.sender]; if( acc.balance>=MinSum && acc.balance>=_am && now>acc.unlockTime) { if(msg.sender.call.value(_am)()) { acc.balance-=_am; LogFile.AddMessage(msg.sender,_am,\"Collect\"); } } }",
        "file_name": "vul5I_77.sol",
        "final_score": 7.5
    },
    {
        "function_name": "AddMessage",
        "vulnerability": "State Manipulation",
        "criticism": "The reasoning is correct that the AddMessage function is vulnerable to state manipulation attack. The code directly modifies the LastMsg struct and pushes it into the History array without creating a new instance of the struct, allowing an attacker to manipulate the transaction history. The severity of this vulnerability is moderate as it can impact the integrity of transaction history. The profitability is low as an attacker cannot directly profit from this vulnerability.",
        "correctness": 7,
        "severity": 5,
        "profitability": 2,
        "reason": "The AddMessage function is vulnerable to state manipulation attack. The code directly modifies the LastMsg struct and pushes it into the History array without creating a new instance of the struct. This allows an attacker to modify the LastMsg struct and manipulate the transaction history.",
        "code": "function AddMessage(address _adr,uint _val,string _data) public { LastMsg.Sender = _adr; LastMsg.Time = now; LastMsg.Val = _val; LastMsg.Data = _data; History.push(LastMsg); }",
        "file_name": "vul5I_77.sol",
        "final_score": 5.25
    }
]