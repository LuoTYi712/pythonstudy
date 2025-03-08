#请输入一个字符串，再输入要添加的某若干个字符 ，大小写不用区分，
# 统计出字符串中重复字符的个数，并输出重复字符及其重复次数
def count_repeated_characters(original_string, additional_chars):
    # 将输入字符串和附加字符合并，并转换为小写
    combined_string = (original_string + additional_chars).lower()

    # 创建一个字典来统计字符出现的次数
    char_count = {}

    # 统计每个字符的出现次数
    for char in combined_string:
        if char in char_count:
            char_count[char] += 1
        else:
            char_count[char] = 1

    # 创建一个字典来存储重复的字符及其出现次数
    repeated_chars = {char: count for char, count in char_count.items() if count > 1}

    return repeated_chars


def main():
    # 获取用户输入
    original_string = input("请输入一个字符串: ")
    additional_chars = input("请输入要添加的若干个字符: ")

    # 统计重复字符及其次数
    repeated_chars = count_repeated_characters(original_string, additional_chars)

    # 输出结果
    if repeated_chars:
        print("重复字符及其重复次数:")
        for char, count in repeated_chars.items():
            print(f"'{char}': {count}次")
    else:
        print("没有重复字符。")


if __name__ == "__main__":
    main()