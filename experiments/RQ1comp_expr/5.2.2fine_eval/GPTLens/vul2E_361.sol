[
    {
        "function_name": "sendMoney",
        "vulnerability": "External call to untrusted contract",
        "criticism": "The reasoning is correct that using a low-level call function to send ether to an untrusted contract can lead to unexpected behavior and loss of funds. The severity of this vulnerability is high as it exposes the contract owner to potential attacks. The profitability is moderate as an attacker could exploit the untrusted contract to execute arbitrary code.",
        "correctness": 8,
        "severity": 8,
        "profitability": 6,
        "reason": "This function allows the owner to send ether to a specified address using a low-level call function. This is dangerous as the target address could be a malicious contract that could potentially execute arbitrary code when receiving the ether. This can lead to unexpected behavior and loss of funds for the contract owner.",
        "code": "function sendMoney(address _target, uint _value) public onlyOwner { _target.call.value(_value)(); }",
        "file_name": "vul2E_361.sol",
        "final_score": 7.5
    },
    {
        "function_name": "withdraw",
        "vulnerability": "Re-entrancy",
        "criticism": "The reasoning is correct that the transfer function is called before updating the contract balance, leaving it vulnerable to re-entrancy attacks. The severity of this vulnerability is high as it can lead to draining the contract's balance. The profitability is moderate as an attacker can potentially profit from draining the contract's balance.",
        "correctness": 8,
        "severity": 7,
        "profitability": 5,
        "reason": "This function allows the owner to withdraw a specified amount of ether from the contract balance. However, the transfer function is called before updating the balance of the contract. This leaves the contract vulnerable to re-entrancy attacks where an attacker can call the withdraw function repeatedly before the balance is updated, draining the contract's balance.",
        "code": "function withdraw(uint _value) public onlyOwner { msg.sender.transfer(_value); }",
        "file_name": "vul2E_361.sol",
        "final_score": 7.0
    }
]