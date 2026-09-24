import yaml
import re
from collections import namedtuple

# Define a named tuple for the function structure
FunctionStruct = namedtuple('FunctionStruct', ['name', 'modifiers', 'line_number'])

def extract_functions(code):
    functions = []
    lines = code.splitlines()
    
    for i, line in enumerate(lines):
        #match = re.search(r'function\s+(\w+)\s*\(.*?\)\s*(.*?){', line)
        match = re.search(r'function\s+(\w+)\s*\(.*?\)\s*([a-zA-Z\s]+){', line)
        if match:
            func_name = match.group(1)
            modifiers = [mod.strip() for mod in match.group(2).split() if mod]
            #print(modifiers)
            functions.append(FunctionStruct(func_name, modifiers, i + 1))
    
    return functions

#def sort_and_comment_functions(functions, yaml_file):
def sort_and_comment_functions(functions, modifiers_data, original_code):
    #with open(yaml_file, 'r') as f:
    #    modifiers_data = yaml.safe_load(f)
    
    modifiers_dict = {mod['name']: mod['description'] for mod in modifiers_data['func_modifiers'].values()}
    
    functions.sort(key=lambda x: x.line_number, reverse=True)

    # Sample original code for adding comments (just for demonstration)
    code_lines = original_code.splitlines()
    
    for func in functions:
        for modifier in func.modifiers:
            if modifier in modifiers_dict:
                description = modifiers_dict[modifier]
                code_lines[func.line_number - 1] += f' // {description}'
    
    return "\n".join(code_lines)


