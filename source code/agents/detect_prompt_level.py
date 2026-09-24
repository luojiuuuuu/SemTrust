#-----------------change---------------
from langchain.prompts import ChatPromptTemplate, PromptTemplate

SINGLE_STEP_SYSTEM_TEMPLATE = """
You are a smart contract auditor. You will be asked to check if there are any vulnerabilities in a given contract. 

Each vul consists of fine-grained vul types that belong to different vul level, S, M and Q:
1. [S] is intended to allow an unguided automated tool to analyze most contracts' bytecode and source code, and determine whether they meet the requirements.
2. [M] means that the Tested Code has been carefully reviewed by a human auditor or team, doing a manual analysis, and important security issues have been addressed to their satisfaction.
3. [Q] means checking that the intended functionality of Tested code is sufficiently well documented that its functional correctness can be verified, that the code and documentation has been thoroughly reviewed by a human auditor or audit team to ensure that they are both internally coherent and consistent with each other, carefully enough to identify complex security vulnerabilities. 
Hence, each fine-grained vul types can be represented in the format of `[vul level] vul name`, e.g., `[S]Unprotected SELFDESTRUCT Instruction`.

The levels of BASE, S, M, and Q have an incremental relationship, so that high-level judgments are made when the lower level is met, and only the highest level is output. If the highest level is the base level, no output is required.

The smart contract auditor consider the following vuls and corresponding detection rules: 
{vulnerabilities_str} 

Note: Judgment is made only by code semantics and given Detection rules. The presence of a corresponding pattern indicates the presence of a vulnerability corresponding to that pattern, and the absence of a corresponding pattern indicates the absence of a corresponding vulnerability.

"""

SINGLE_STEP_SYSTEM_PROMPT = PromptTemplate(
    template=SINGLE_STEP_SYSTEM_TEMPLATE, input_variables=["vulnerabilities_str"]
)


EXAMPLE_PROMPT_PREFIX = """
Here are some examples:
(BEGIN OF EXAMPLES)
"""

EXAMPLE_PROMPT_SUFFIX = """(END OF EXAMPLES)"""

EXAMPLE_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", 
"""
Here is an example:
[BEGIN OF THE EXAMPLE]

"""),
        ("human", 
"""EXAMPLE INPUT CONTRACT: 
{input}
"""),
        ("ai",
"""EXAMPLE OUTPUT: 
{output}
"""),
        ("system", 
"""[END OF EXAMPLES]
[NOTE: Do not include the example results in the output!]
"""),
    ]
)

ACT_TEMPLATE = """
Remember to think step by step and generate a list of possible vulnerability types and corresponding vulnerability levels in the given contract and give the analysis process.

The given solidity code is preprocessed, the type of the call or special member variable is indicated within "[ ]", "//" followed by an explanation of the solidity built-in functions. 

The given Smart Contract is as follows:

{contract}

Now, Please list the vulnerabilities and their corresponding vulnerability levels in the contract, attaching the analysis process.

The same vulnerability location may involve multiple vulnerabilities, which need to be listed in separate items.

Please strictly adhere to the output format specified in the prompt and remember that the vulnerability level can only be one of [Base], [S], [M], [Q] and the vulnerability type name can only come from the previous predefined list ['Unprotected SELFDESTRUCT Instruction', 'Exception Handling', 'Unexpected Ether balance', 'Reentrancy Attacks', 'Hash Collisions With Multiple Variable Length Arguments', 'Delegatecall to Untrusted Callee', 'Assert Violation', 'Gas Problem']. 

Be sure to place the vulnerability types in a given contract after the corresponding vulnerability levels, starting each vulnerability type with # and separating different vulnerability types with a comma. For example, "#[S]Assert Violation, #[M]Delegatecall to Untrusted Callee, #[Q]Gas Problem", or "#[Q]Assert Violation".

Note: For vulnerability types in the contract, be sure to provide the location of the vulnerability in the contract and the process of analysis.

"""

ACT_PROMPT = PromptTemplate(template=ACT_TEMPLATE, input_variables=["contract"])

JUDGE_TEMPLATE = """
Please check whether the analysis in the Vulnerability Detection module is correct based on the information in the Vulnerability Patterns module, the Contract Code and some Notes. Then modify the wrong parts based on the original format and output the vulnerabilities that do exist in the contract.

Vulnerability Patterns:
{vulnerabilities_str} 

Contract Code:
{contract} 

Vulnerability Detection:
{vulnerabilities_det} 

Notes:
For the Unprotected SELFDESTRUCT Instruction vulnerability, the presence of the selfdestruct() or suicide() function in the corresponding location of the contract source code is required.
For the Exception Handling vulnerability, the presence of the call() or delegatecall() or staticcall() or send() function in the corresponding location of the contract source code is required.
For the Hash Collisions With Multiple Variable Length Arguments vulnerability, the presence of the abi.encodePacked() function in the corresponding location of the contract source code is required.
For the Delegatecall to Untrusted Callee vulnerability, the presence of the delegatecall() function in the corresponding location of the contract source code is required.
For the Assert Violation vulnerability, the presence of the assert() function in the corresponding location of the contract source code is required.
For the Unexpected Ether balance vulnerability, the presence of the xxx.balance and "==" in the corresponding location of the contract source code is required.

Please remove duplicate vulnerabilities and vulnerabilities with no analysis process.

Be sure to place the vulnerability types in a given contract after the corresponding vulnerability levels, starting each vulnerability type with # and separating different vulnerability types with a comma. For example, "#[S]Assert Violation, #[M]Delegatecall to Untrusted Callee, #[Q]Gas Problem", or "#[Q]Assert Violation".

Please analyze the different vulnerabilities in multiple outputs, the sample output is:

#[S]Unprotected SELFDESTRUCT Instruction
Location: contract SuicideEasily - function suicideSelf - selfdestruct(_Beneficiary)
Analysis: 1. The `suicideSelf` function contains a `selfdestruct` operation without any access control.
2. Lack of permission control over the `selfdestruct` operation allows any address to call this function and destroy the contract.

#[Base]Exception Handling
Location: contract Token - function changeOwner - if (msg.sender != owner) throw
Analysis: The `changeOwner` function uses a low-level call function `throw` for external calls without proper exception handling within a conditional statement.

Don't have merged output such as:

#[S]Unprotected SELFDESTRUCT Instruction, #[Base]Exception Handling
Location: contract SuicideEasily - function suicideSelf - selfdestruct(_Beneficiary), contract Token - function changeOwner - if (msg.sender != owner) throw
Analysis: The `suicideSelf` function contains a `selfdestruct` operation without any access control. Lack of permission control over the `selfdestruct` operation allows any address to call this function and destroy the contract. The `changeOwner` function uses a low-level call function `throw` for external calls without proper exception handling within a conditional statement.

Please do not include vulnerabilities in the output that do not exist in the contract or are incorrect.

"""

JUDGE_PROMPT = PromptTemplate(template=JUDGE_TEMPLATE, input_variables=["vulnerabilities_str", "contract", "vulnerabilities_det"])