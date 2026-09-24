import json
import re

# 定义结构体
class Library:
    def __init__(self, name):
        self.name = name
        self.funcname = []
        self.eventname = []

class Contract:
    def __init__(self, name):
        self.name = name
        self.funcname = []
        self.eventname = []

def extract_libraries_and_contracts(json_data):
    libraries = []
    contracts = []

    if isinstance(json_data, dict):
        if json_data.get("nodeType") == "ContractDefinition":
            contract_kind = json_data.get("contractKind")
            name = json_data.get("name")
            
            if contract_kind == "library":
                library = Library(name)
                # 查找 FunctionDefinition 和 EventDefinition
                for node in json_data.get("nodes", []):
                    if node.get("nodeType") == "FunctionDefinition":
                        func_name = node.get("name", "")
                        if func_name:
                            library.funcname.append(func_name)
                    elif node.get("nodeType") == "EventDefinition":
                        event_name = node.get("name", "")
                        if event_name:
                            library.eventname.append(event_name)
                libraries.append(library)
            elif contract_kind == "contract":
                contract = Contract(name)
                # 查找 FunctionDefinition 和 EventDefinition
                for node in json_data.get("nodes", []):
                    if node.get("nodeType") == "FunctionDefinition":
                        func_name = node.get("name", "")
                        if func_name:
                            contract.funcname.append(func_name)
                    elif node.get("nodeType") == "EventDefinition":
                        event_name = node.get("name", "")
                        if event_name:
                            contract.eventname.append(event_name)
                contracts.append(contract)
        
        # 递归处理字典中的每个键值对
        for key, value in json_data.items():
            lib, cont = extract_libraries_and_contracts(value)
            libraries.extend(lib)
            contracts.extend(cont)
    elif isinstance(json_data, list):
        # 如果当前项是列表，递归处理列表中的每一项
        for item in json_data:
            lib, cont = extract_libraries_and_contracts(item)
            libraries.extend(lib)
            contracts.extend(cont)
    
    return libraries, contracts


