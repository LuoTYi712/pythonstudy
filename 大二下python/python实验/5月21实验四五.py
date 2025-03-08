from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# 数据集
data = [
    ('1000025', 'b', 5, 1, 1, 1, 2, 1, 3, 1, 1),
    ('1002945', 'b', 5, 4, 4, 5, 7, 10, 3, 2, 1),
    ('1015425', 'b', 3, 1, 1, 1, 2, 2, 3, 1, 1),
    ('1016277', 'b', 6, 8, 8, 1, 3, 4, 3, 7, 1),
    ('1017023', 'b', 4, 1, 1, 3, 2, 1, 3, 1, 1),
    ('1017122', 'm', 8, 10, 10, 8, 7, 10, 9, 7, 1),
    ('1018099', 'b', 1, 1, 1, 1, 2, 10, 3, 1, 1),
    ('1018561', 'b', 2, 1, 2, 1, 2, 1, 3, 1, 1)
]

# 提取特征和标签
X = []
y = []
for sample in data:
    X.append(sample[2:])  # 特征
    y.append(1 if sample[1] == 'm' else 0)  # 标签：恶性为1，良性为0

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 训练决策树模型
clf = DecisionTreeClassifier()
clf.fit(X_train, y_train)

# 预测
y_pred = clf.predict(X_test)

# 评估
print("准确率：", accuracy_score(y_test, y_pred))