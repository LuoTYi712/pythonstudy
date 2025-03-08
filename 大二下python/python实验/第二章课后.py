import random


def generate_and_sort_list():
    # 生成包含20个随机数的列表，范围在1到100之间
    random_list = [random.randint(1, 100) for _ in range(20)]

    print("原始列表:")
    print(random_list)

    # 将前10个元素升序排列
    first_half_sorted = sorted(random_list[:10])

    # 将后10个元素降序排列
    second_half_sorted = sorted(random_list[10:], reverse=True)

    # 合并两个部分
    sorted_list = first_half_sorted + second_half_sorted

    print("\n排序后的列表:")
    print(sorted_list)


if __name__ == "__main__":
    generate_and_sort_list()