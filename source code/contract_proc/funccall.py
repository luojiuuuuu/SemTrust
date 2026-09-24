class External_UserFuncCall:
    def __init__(self, funcname, funclocation):
        self.type = "External_UserFuncCall"
        self.funcname = funcname
        self.funclocation = funclocation

class Contract_Var:
    def __init__(self, contractname, contractvarname):
        self.contractname = contractname
        self.contractvarname = contractvarname

def extract_contract_vars(json_data, contracts, libraries):
    contract_vars = []

    if isinstance(json_data, dict):
        if json_data.get("nodeType") == "VariableDeclaration":

            name = json_data.get("name", "")
            src = json_data.get("src", "")
            location = [int(num) for num in src.split(':')[:2]]  # 获取 src 的前两位数字
            
            identifier = json_data.get("typeName", [])
            if identifier and isinstance(identifier, dict) and identifier.get("nodeType") == "UserDefinedTypeName":
                
                contract_name = identifier.get("name")
                contract_src = identifier.get("src", "")
                contract_location = [int(num) for num in src.split(':')[:2]]  # 获取前两位数字

                # 判断是否在 Contracts 中
                if any(contract_name in contract.name for contract in contracts):
                    contract_vars.append(Contract_Var(contract_name, name))
                    
        # 递归处理字典中的每个键值对
        for key, value in json_data.items():
            contract_vars.extend(extract_contract_vars(value, contracts, libraries))
    elif isinstance(json_data, list):
        # 如果当前项是列表，递归处理列表中的每一项
        for item in json_data:
            contract_vars.extend(extract_contract_vars(item, contracts, libraries))

    return contract_vars

def extract_external_functioncall(json_data, contract_vars):
    external_functioncalls = []

    if isinstance(json_data, dict):
        if json_data.get("nodeType") == "MemberAccess":
            member_name = json_data.get("memberName", "")
            member_src = json_data.get("src", "")
            member_location = [int(num) for num in member_src.split(':')[:2]]  # 获取 src 的前两位数字
            expression = json_data.get("expression", {})
            if expression.get("nodeType") == "Identifier":
                name = json_data.get("name", "")
                src = json_data.get("src", "")
                location = [int(num) for num in src.split(':')[:2]]  # 获取 src 的前两位数字
                if any(name in contract_var.contractname for contract_var in contract_vars):
                    # 创建 SpecialMember 结构体并保存
                    external_functioncalls.append(External_UserFuncCall(member_name, member_location))


        # 递归处理字典中的每个键值对
        for key, value in json_data.items():
            external_functioncalls.extend(extract_external_functioncall(value, contract_vars))
    elif isinstance(json_data, list):
        # 如果当前项是列表，递归处理列表中的每一项
        for item in json_data:
            external_functioncalls.extend(extract_external_functioncall(item, contract_vars))

    return external_functioncalls

# 定义结构体
class MemberFuncCall:
    def __init__(self, funcname, funclocation):
        self.type = "MemberFuncCall"
        self.funcname = funcname
        self.funclocation = funclocation

class Internal_UserFuncCall:
    def __init__(self, funcname, funclocation):
        self.type = "Internal_UserFuncCall"
        self.funcname = funcname
        self.funclocation = funclocation

class BuiltinFuncCall:
    def __init__(self, funcname, funclocation):
        self.type = "BuiltinFuncCall"
        self.funcname = funcname
        self.funclocation = funclocation

class LibraryFuncCall:
    def __init__(self, funcname, funclocation):
        self.type = "LibraryFuncCall"
        self.funcname = funcname
        self.funclocation = funclocation

class EventCall:
    def __init__(self, funcname, funclocation):
        self.type = "EventCall"
        self.funcname = funcname
        self.funclocation = funclocation

def extract_function_calls(json_data, contracts, libraries):
    function_calls = []

    if isinstance(json_data, dict):
        if json_data.get("nodeType") == "FunctionCall":
            # 处理 FunctionCall 节点
            identifier = json_data.get("expression", [])
            if identifier and isinstance(identifier, dict) and identifier.get("nodeType") == "Identifier":
                name = identifier.get("name")
                src = identifier.get("src", "")
                funclocation = [int(num) for num in src.split(':')[:2]]  # 获取前两位数字

                # 判断是否在 Contracts 中
                if any(name in contract.funcname for contract in contracts):
                    function_calls.append(Internal_UserFuncCall(name, funclocation))
                elif any(name in contract.eventname for contract in contracts):
                    function_calls.append(EventCall(name, funclocation))
                else:
                    function_calls.append(BuiltinFuncCall(name, funclocation))
            elif identifier and isinstance(identifier, dict) and identifier.get("nodeType") == "MemberAccess":
                member_name = identifier.get("memberName")
                src = identifier.get("src", "")
                funclocation = [int(num) for num in src.split(':')[:2]]

                # 判断是否在 Libraries 中
                if any(member_name in library.funcname for library in libraries):
                    function_calls.append(LibraryFuncCall(member_name, funclocation))
                else:
                    function_calls.append(MemberFuncCall(member_name, funclocation))
                    
        # 递归处理字典中的每个键值对
        for key, value in json_data.items():
            function_calls.extend(extract_function_calls(value, contracts, libraries))
    elif isinstance(json_data, list):
        # 如果当前项是列表，递归处理列表中的每一项
        for item in json_data:
            function_calls.extend(extract_function_calls(item, contracts, libraries))

    return function_calls