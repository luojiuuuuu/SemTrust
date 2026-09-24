import json
import yaml
from collections import namedtuple
from contract_proc.lib_con_extract import extract_libraries_and_contracts
from contract_proc.funccall import extract_function_calls
from contract_proc.usrmodifier_remove import process_solidity_code
from contract_proc.string_insert import insert_string
from contract_proc.specialmember import extract_special_members
from contract_proc.funccall import extract_contract_vars, extract_external_functioncall, extract_function_calls
from contract_proc.code_format import format_code
from contract_proc.builtinmodifier_info_add import extract_functions, sort_and_comment_functions

import chardet

# 从JSON文件加载数据
def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as file:
        return json.load(file)

class Information:
    def __init__(self, name, infotype, infoloc_start, infoloc_end, infodescription, infoadd):
        self.name = name
        self.infotype = infotype
        self.infoloc_start = infoloc_start
        self.infoloc_end = infoloc_end
        self.infodescription = infodescription
        self.infoadd = infoadd

def proc_contract(sourcecode_path, file_path):

    #file_path = 'test/test.sol_json.ast'  # JSON文件的路径
    #sourcecode_path = "test/test"
    json_data = load_json(file_path)

    #with open(sourcecode_path,"r") as f:
    with open(sourcecode_path,"r", encoding = 'utf-8', errors = 'replace') as f:
        sourcecode = f.read()  

    import yaml

    # 读取 YAML 文件
    with open('contract_proc/solidity_knowledge.yaml', 'r', encoding='utf-8') as file:
        knowledge = yaml.safe_load(file)

    # 提取库和合约
    libraries, contracts = extract_libraries_and_contracts(json_data)

    # 输出结果
    # print("Libraries:")
    # for library in libraries:
    #     print(f"Name: {library.name}, Functions: {library.funcname}, Events: {library.eventname}")

    # print("\n")

    # print("Contracts:")
    # for contract in contracts:
    #     print(f"Name: {contract.name}, Functions: {contract.funcname}, Events: {contract.eventname}")

    # print("\n")

    # 提取 FunctionCall
    function_calls = extract_function_calls(json_data, contracts, libraries)

    # 输出结果

    informations = []

    # print("Function Calls:")
    for call in function_calls:
        # print(f"Func Type: {call.type}, Func Name: {call.funcname}, Func Location: {call.funclocation}")

        # print(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])])

        if(call.type == "MemberFuncCall"):
            name = call.funcname.split('.')[-1]
            functype = "[MemberFuncCall]"
            if(name == "send" or name == "call" or name == "delegatecall" or name == "staticcall"):
                functype = "[LowLevel_MemberFuncCall]"
            # print(name)
            desc = ""
            for item in knowledge["Solidity_Knowledge"]["builtin_func"]:
                #print(knowledge["Solidity_Knowledge"]["builtin_func"][item]["name"])
                if knowledge["Solidity_Knowledge"]["builtin_func"][item]["name"] == name:
                    #print(knowledge["Solidity_Knowledge"]["builtin_func"][item]["description"])
                    desc = name + "() means " + knowledge["Solidity_Knowledge"]["builtin_func"][item]["description"]
            if(len(desc)>0):
                informations.append(Information(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])], call.type, call.funclocation[0], call.funclocation[1], desc, functype))
            #sourcecode = insert_string(sourcecode, "[MemberFuncCall]", int(call.funclocation[0])+int(call.funclocation[1]))
        if(call.type == "Internal_UserFuncCall"):
            desc = ""
            informations.append(Information(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])], call.type, call.funclocation[0], call.funclocation[1], desc, "[Internal_UserFuncCall]"))
        if(call.type == "BuiltinFuncCall"):
            desc = ""
            for item in knowledge["Solidity_Knowledge"]["builtin_func"]:
                #print(knowledge["Solidity_Knowledge"]["builtin_func"][item]["name"])
                if knowledge["Solidity_Knowledge"]["builtin_func"][item]["name"] == call.funcname:
                    #print(knowledge["Solidity_Knowledge"]["builtin_func"][item]["description"])
                    desc = call.funcname + "() means " + knowledge["Solidity_Knowledge"]["builtin_func"][item]["description"]
            if(len(desc)>0):
                informations.append(Information(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])], call.type, call.funclocation[0], call.funclocation[1], desc, "[BuiltinFuncCall]"))
        if(call.type == "LibraryFuncCall"):
            desc = ""
            informations.append(Information(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])], call.type, call.funclocation[0], call.funclocation[1], desc, "[LibraryFuncCall]"))
        if(call.type == "EventCall"):
            desc = ""
            informations.append(Information(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])], call.type, call.funclocation[0], call.funclocation[1], desc, "[EventCall]"))

    # print("\n")

    # 提取 SpecialMember
    special_members = extract_special_members(json_data)

    # 输出结果
    # print("Special Members:")
    for member in special_members:
        # print(f"Member Name: {member.membername}, Member Location: {member.memberlocation}")

        # print(sourcecode[int(member.memberlocation[0]):int(member.memberlocation[0])+int(member.memberlocation[1])])

        name = member.membername.split('.')[-1]
        # print(name)
        desc = ""
        for item in knowledge["Solidity_Knowledge"]["built_members"]:
            #print(knowledge["Solidity_Knowledge"]["builtin_func"][item]["name"])
            if knowledge["Solidity_Knowledge"]["built_members"][item]["name"] == name:
                #print(knowledge["Solidity_Knowledge"]["builtin_func"][item]["description"])
                desc = "\"" + name + "\" means " + knowledge["Solidity_Knowledge"]["built_members"][item]["description"]
        if(len(desc)>0):
            informations.append(Information(sourcecode[int(member.memberlocation[0]):int(member.memberlocation[0])+int(member.memberlocation[1])], member.type, member.memberlocation[0], member.memberlocation[1], desc, "[SpecialMember]"))

    # print("\n")

    contract_vars = extract_contract_vars(json_data, contracts, libraries)

    external_functioncalls = extract_external_functioncall(json_data, contract_vars)

    # 输出结果
    # print("Contract Vars:")
    # for contract_var in contract_vars:
    #     print(f"Contract Name: {contract_var.contractname}, Contract Var Name: {contract_var.contractvarname}")

    for call in external_functioncalls:
        # print(f"Func Type: {call.type}, Func Name: {call.funcname}, Func Location: {call.funclocation}")
    
        # print(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])])
        
        desc = ""
        informations.append(Information(sourcecode[int(call.funclocation[0]):int(call.funclocation[0])+int(call.funclocation[1])], call.type, call.funclocation[0], call.funclocation[1], desc, "[External_UserFuncCall]"))

    # print("\n")

    # print("Function Calls Info:")
    # for info in informations:
    #     print(f"Func Name: {info.name}, Func Info: {info.infotype}, Func Info Start: {info.infoloc_start}, Func Info End: {info.infoloc_end}, Func Info Description: {info.infodescription}, Func Info Add: {info.infoadd}")

    sorted_informations = sorted(informations, key=lambda x: (x.infoloc_start, x.infoloc_end), reverse=True)

    # print("\n")

    # for info in sorted_informations:
    #     print(f"Func Name: {info.name}, Func Info: {info.infotype}, Func Info Start: {info.infoloc_start}, Func Info End: {info.infoloc_end}, Func Info Description: {info.infodescription}, Func Info Add: {info.infoadd}")

    # print("\n")

    # print(sourcecode)

    new_code = sourcecode
    for info in sorted_informations:

        # print(new_code)
        # print("new_code_len:\n")
        # print(len(new_code))
        # print("insert location:\n")
        # print(info.infoloc_start+info.infoloc_end)

        nnew_code = insert_string(new_code, info.infoadd, info.infoloc_start+info.infoloc_end)
        if(nnew_code == new_code):
            break
        else:
            new_code = nnew_code
        index = info.infoloc_start+info.infoloc_end
        while(new_code[index]!='\n' and index<(len(new_code)-1)):
            index=index+1
        new_code = insert_string(new_code, "//"+info.infodescription, index)

    # print(new_code)

    solidity_code = new_code

    # 处理合约并输出结果
    modified_code = process_solidity_code(solidity_code)
    # print(modified_code)

    code = modified_code

    formatted_code = format_code(code)
    # print(formatted_code)

    funcs = extract_functions(formatted_code)


    FunctionStruct = namedtuple('FunctionStruct', ['name', 'modifiers', 'line_number'])
    #print(funcs)
    # for func in funcs:
    #     print(f"Func Name: {func.name}, Func Modifiers: {func.modifiers}, Func Location: {func.line_number}")

    #updated_code = sort_and_comment_functions(funcs, 'modifiers.yaml')
    updated_code = sort_and_comment_functions(funcs, knowledge["Solidity_Knowledge"], formatted_code)

    # print(updated_code)

    return updated_code


# file_path = 'test/test.sol_json.ast'  # JSON文件的路径
# sourcecode_path = "test/test"
# updated_code = proc_contract(file_path, sourcecode_path)
# print(updated_code)