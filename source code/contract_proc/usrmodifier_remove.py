import re

# 定义结构体保存modifier，包括参数
class Modifier:
    def __init__(self, name, body, params=None):
        self.name = name
        self.body = body
        self.params = params if params else []
        self.params_name = []
        if(params):
            for i in range(len(params)):
                self.params_name.append(self.params[i].split(' ')[-1])
        
def extract_modifiers(solidity_code):
    modifiers = {}
    
    # 正则表达式匹配modifier定义，带参数
    modifier_pattern = r'modifier\s+(\w+)\s*(?:\((.*?)\))?\s*{([^}]*)}'
    matches = re.findall(modifier_pattern, solidity_code, re.DOTALL)

    #print("modifier matched")
    #print(matches)
    
    # 保存modifier的名字、参数和主体内容
    for match in matches:
        modifier_name = match[0]
        modifier_params = [param.strip() for param in match[1].split(',')] if match[1].strip() else []
        modifier_body = match[2].strip()

        if("_;" in modifier_body):
            modifiers[modifier_name] = Modifier(modifier_name, modifier_body, modifier_params)

        #modifiers[modifier_name] = Modifier(modifier_name, modifier_body, modifier_params)
        
        # print(modifier_name)
        # print(modifier_body)
        # print(modifier_params)
        #print(modifiers[modifier_name].params_name)
    
    # 返回不带modifier的代码和modifier字典
    return re.sub(modifier_pattern, '', solidity_code, flags=re.DOTALL), modifiers

def replace_modifiers(solidity_code, modifiers):
    # 正则表达式匹配函数定义，支持多个modifier，modifier可能带参数
    # function_pattern = r'function\s+(\w+)\s*\((.*?)\)\s+public\s+((?:\w+\(.*?\)\s*)+)\s*{([^}]*)}'
    function_pattern = r'function\s+(\w+)\s*\((.*?\))\s+((?:\w+\(.*?\)\s*|\w+\s*)+)\s*{([^}]*)}'

    def replace_modifier_in_function(match):

        function_name = match.group(1)
        params = match.group(2)
        modifiers_in_function = match.group(3)  # 提取函数中所有的modifier
        function_body = match.group(4).strip()

        #print(modifiers_in_function)

        # 匹配每个modifier，并提取其参数
        modifier_usage_pattern = r'(\w+)\((.*?)\)|(\w+)'
        modifier_usages = re.findall(modifier_usage_pattern, modifiers_in_function)
        #print(modifier_usages)

        builtin_modifier=''

        # 从后往前依次替换modifier
        for modifier_usage in reversed(modifier_usages):
            if(len(modifier_usage[1])==0):
                modifier_name = modifier_usage[2]
            else:
                modifier_name = modifier_usage[0]
                modifier_args = [arg.strip() for arg in modifier_usage[1].split(',')]

            if modifier_name in modifiers:
                # 获取对应modifier的主体内容
                modifier = modifiers[modifier_name]
                modifier_body = modifier.body

                if(len(modifier_usage[1])!=0):    

                    # 将modifier的参数替换为函数中传入的参数值
                    for param, arg in zip(modifier.params_name, modifier_args):
                        #print(param)
                        #print(arg)
                        modifier_body = re.sub(r'\b' + re.escape(param) + r'\b', arg, modifier_body)

                # 替换modifier中的 "_" 为当前函数体
                function_body = modifier_body.replace('_;', function_body)
            else:              
                if(builtin_modifier==''):
                    builtin_modifier=str(modifier_usage[2])
                else:
                    builtin_modifier=str(modifier_usage[2])+' '+builtin_modifier         
        
        # 返回替换后的函数
        #return f'function {function_name}({params}) public {{\n    {function_body}\n}}'
        return f'function {function_name}({params}) {builtin_modifier} {{\n    {function_body}\n}}'

    # 替换包含modifier的函数体
    #modified_code = re.sub(function_pattern, replace_modifier_in_function, solidity_code, flags=re.DOTALL)
    modified_code = re.sub(function_pattern, replace_modifier_in_function, solidity_code)
    return modified_code

# 主处理函数
def process_solidity_code(solidity_code):
    # 提取并删除modifier
    cleaned_code, modifiers = extract_modifiers(solidity_code)
    # print(cleaned_code)
    # print(modifiers)

    if(len(modifiers)==0):
        return cleaned_code
    
    # 替换函数中的modifier内容
    modified_code = replace_modifiers(cleaned_code, modifiers)
    # print(modified_code)
    
    return modified_code
