def insert_string(original, insert, position):
    # 确保位置在字符串长度范围内
    if position < 0 or position > len(original):
        return original
        #raise ValueError("Position is out of range.")
    
    # 使用切片在指定位置插入字符串
    return original[:position] + insert + original[position:]

