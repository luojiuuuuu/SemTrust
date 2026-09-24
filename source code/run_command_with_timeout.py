import subprocess
import os

def run_command_with_timeout(command, timeout=60):
    try:
        # 使用subprocess.run执行命令，捕获输出并设置超时
        result = subprocess.run(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        
        # 尝试使用不同编码解码输出
        try:
            # 先尝试用utf-8解码
            output = result.stdout.decode('utf-8')
            error = result.stderr.decode('utf-8')
        except UnicodeDecodeError:
            # 如果失败，则使用gbk解码（适用于中文系统），或者忽略无法解码的字符
            output = result.stdout.decode('gbk', errors='ignore')
            error = result.stderr.decode('gbk', errors='ignore')
        
        # 打印命令输出
        # print("Command Output:", output)
        # print("Command Error:", error)
        
        # print(output)
        # print(error)
        
        return result.returncode  # 返回命令执行的返回码
    except subprocess.TimeoutExpired:
        print(f"Command '{command}' timed out after {timeout} seconds.")
        return None  # 返回None表示超时

# 示例命令，调用系统的"ls"命令或你需要的其他命令
# command = "solc-select install 0.5.5"
# return_code = run_command_with_timeout(command)

