# 定义结构体
class SpecialMember:
    def __init__(self, membername, memberlocation):
        self.type = "SpecialMember"
        self.membername = membername
        self.memberlocation = memberlocation
        
def extract_special_members(json_data):
    special_members = []

    if isinstance(json_data, dict):
        if json_data.get("nodeType") == "MemberAccess":
            # # 检查 expression 内的 nodeType 是否为 Identifier
            # expression = json_data.get("expression", {})
            # if expression.get("nodeType") == "Identifier":
            #     member_name = json_data.get("memberName", "")
            #     src = json_data.get("src", "")
            #     member_location = [int(num) for num in src.split(':')[:2]]  # 获取 src 的前两位数字

            #     # 创建 SpecialMember 结构体并保存
            #     special_members.append(SpecialMember(member_name, member_location))
            member_name = json_data.get("memberName", "")
            src = json_data.get("src", "")
            member_location = [int(num) for num in src.split(':')[:2]]  # 获取 src 的前两位数字

            # 创建 SpecialMember 结构体并保存
            special_members.append(SpecialMember(member_name, member_location))

        # 递归处理字典中的每个键值对
        for key, value in json_data.items():
            special_members.extend(extract_special_members(value))
    elif isinstance(json_data, list):
        # 如果当前项是列表，递归处理列表中的每一项
        for item in json_data:
            special_members.extend(extract_special_members(item))

    return special_members