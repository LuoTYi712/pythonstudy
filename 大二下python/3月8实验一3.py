import random
a=[random.randint(0,9)for i in range(10)]
print("初始数列：",a)
b=random.randint(0,len(a)-1)
a.insert(b,5)
print("插入5：",a)
a.insert(5,99)
print("第六位插入99：",a)
max=max(a)
print("最大数：",max)
ou=[a[x] for x in range(1,len(a),2)]
print("偶数位的数：",ou)