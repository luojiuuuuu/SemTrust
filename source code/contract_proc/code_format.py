def format_code(code: str) -> str:
    lines = code.splitlines()  # 将代码按行分割
    formatted_lines = []  # 存储格式化后的代码行
    indent_level = 0  # 当前缩进等级
    prev_empty_line = False  # 跟踪前一行是否是空行

    for line in lines:
        stripped_line = line.strip()  # 去除行首尾空格

        if not stripped_line:  # 如果是空行
            if not prev_empty_line:  # 跳过连续空行，只保留一个
                formatted_lines.append('')
            prev_empty_line = True
            continue
        else:
            prev_empty_line = False

        # 如果当前行是右括号，则减少缩进
        if stripped_line.startswith('}'):
            indent_level -= 1

        # 根据缩进等级添加缩进
        formatted_line = ' ' * (indent_level * 4) + stripped_line
        formatted_lines.append(formatted_line)

        # 如果当前行是左括号，则增加缩进
        if stripped_line.endswith('{'):
            indent_level += 1

    # 将格式化的行合并为字符串并返回
    return '\n'.join(formatted_lines)

