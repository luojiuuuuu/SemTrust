[
    {
        "function_name": "Collect",
        "vulnerability": "Reentrancy",
        "criticism": "The reasoning is correct that the Collect function is vulnerable to reentrancy attack due to the external call to msg.sender before updating the balance. This allows an attacker to repeatedly call the Collect function and drain the contract's balance. The severity of this vulnerability is high as it can lead to a significant loss of funds. The profitability is moderate as an attacker can potentially profit from draining the contract's balance.",
        "correctness": 9,
        "severity": 8,
        "profitability": 6,
        "reason": "The Collect function is vulnerable to reentrancy attack as the external call to msg.sender can execute malicious code before updating the balance. This allows an attacker to repeatedly call the Collect function and drain the contract's balance.",
        "code": "function Collect(uint _am) public payable { var acc = Acc[msg.sender]; if( acc.balance>=MinSum && acc.balance>=_am && now>acc.unlockTime) { if(msg.sender.call.value(_am)()) { acc.balance-=_am; LogFile.AddMessage(msg.sender,_am,\"Collect\"); } } }",
        "file_name": "vul5F_90.sol",
        "final_score": 8.0
    },
    {
        "function_name": "AddMessage",
        "vulnerability": "Unbounded Array Growth",
        "criticism": "The reasoning is correct that the AddMessage function is vulnerable to unbounded array growth as it allows for unlimited messages to be added to the History array. An attacker could spam the function with multiple messages, causing the contract to run out of gas and become unusable. The severity of this vulnerability is high as it can render the contract unusable. The profitability is low as it does not directly benefit an attacker.",
        "correctness": 9,
        "severity": 9,
        "profitability": 2,
        "reason": "The AddMessage function is vulnerable to unbounded array growth as it allows for unlimited messages to be added to the History array. An attacker could spam the function with multiple messages, causing the contract to run out of gas and become unusable.",
        "code": "function AddMessage(address _adr,uint _val,string _data) public { LastMsg.Sender = _adr; LastMsg.Time = now; LastMsg.Val = _val; LastMsg.Data = _data; History.push(LastMsg); }",
        "file_name": "vul5F_90.sol",
        "final_score": 7.25
    },
    {
        "function_name": "Put",
        "vulnerability": "Integer Overflow",
        "criticism": "The reasoning is correct that the Put function is vulnerable to integer overflow due to the lack of a check to prevent the balance from overflowing. An attacker could deposit a large amount of ether to cause the balance to overflow and disrupt the contract's logic. The severity of this vulnerability is moderate as it can disrupt the contract's functionality. The profitability is low as it does not directly benefit an attacker.",
        "correctness": 9,
        "severity": 5,
        "profitability": 2,
        "reason": "The Put function is vulnerable to integer overflow as there is no check to prevent the balance from overflowing. An attacker could deposit a large amount of ether to cause the balance to overflow and potentially disrupt the contract's logic.",
        "code": "function Put(uint _unlockTime) public payable { var acc = Acc[msg.sender]; acc.balance += msg.value; acc.unlockTime = _unlockTime>now?_unlockTime:now; LogFile.AddMessage(msg.sender,msg.value,\"Put\"); }",
        "file_name": "vul5F_90.sol",
        "final_score": 6.25
    }
]