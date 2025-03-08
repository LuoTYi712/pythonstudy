import random

# 生成包含10个0到9之间的随机整数的列表
numbers = [random.randint(0, 9) for _ in range(10)]
print("初始数列：", numbers)

# 随机选择一个位置插入元素5
insert_position = random.randint(0, len(numbers) - 1)
numbers.insert(insert_position, 5)
print("插入5后：", numbers)

# 在第六个位置（0-based index为5）插入元素99
numbers.insert(5, 99)
print("第六位插入99后：", numbers)

# 寻找列表中的最大值
max_value = max(numbers)
print("最大数：", max_value)

# 输出偶数位置（0-based index）的值
even_index_values = [numbers[i] for i in range(0, len(numbers), 2)]
print("偶数位的数：", even_index_values)