def reverse_string(s):
    """
    递归实现字符串反序
    :param s: 要反序的字符串
    :return: 反序后的字符串
    """
    # 基线条件：空字符串或单字符
    if len(s) <= 1:
        return s
    # 递归条件：第一个字符移到末尾
    return reverse_string(s[1:]) + s[0]

# 测试示例
test_str = "Hello World!"
print(f"原始字符串: {test_str}")
print(f"反序结果: {reverse_string(test_str)}")

# 带异常处理的版本
def safe_reverse_string():
    """
    带输入验证的字符串反序
    """
    while True:
        try:
            s = input("请输入要反序的字符串: ")
            if not isinstance(s, str):
                raise TypeError("输入必须是字符串")
            print(f"反序结果: {reverse_string(s)}")
            break
        except Exception as e:
            print(f"错误: {e}")

# 测试
safe_reverse_string()