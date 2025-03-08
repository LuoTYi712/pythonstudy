import numpy as np
from math import log2


class ID3DecisionTree:
    def __init__(self, max_depth=1):
        self.max_depth = max_depth
        self.tree = None

    def _entropy(self, y):
        """计算熵"""
        classes = np.unique(y)
        entropy = 0.0
        n = len(y)
        for c in classes:
            p = np.sum(y == c) / n
            if p > 0:
                entropy -= p * log2(p)
        return entropy

    def _information_gain(self, X, y, feature_idx):
        """计算信息增益"""
        n = len(y)
        base_entropy = self._entropy(y)

        feature_values = X[:, feature_idx]
        unique_values = np.unique(feature_values)

        conditional_entropy = 0.0
        for value in unique_values:
            subset_mask = feature_values == value
            subset_y = y[subset_mask]
            if len(subset_y) > 0:
                weight = len(subset_y) / n
                conditional_entropy += weight * self._entropy(subset_y)

        information_gain = base_entropy - conditional_entropy
        return information_gain

    def _find_best_split(self, X, y):
        """找到最佳分裂特征"""
        best_gain = -1
        best_feature = None
        n_features = X.shape[1]

        for feature_idx in range(n_features):
            information_gain = self._information_gain(X, y, feature_idx)
            if information_gain > best_gain:
                best_gain = information_gain
                best_feature = feature_idx

        return best_feature, best_gain

    def _build_tree(self, X, y, depth=0):
        """递归构建决策树"""
        if depth >= self.max_depth or len(np.unique(y)) == 1:
            unique, counts = np.unique(y, return_counts=True)
            return {'leaf': True, 'class': unique[np.argmax(counts)]}

        best_feature, best_gain = self._find_best_split(X, y)

        if best_feature is None or best_gain == 0:
            unique, counts = np.unique(y, return_counts=True)
            return {'leaf': True, 'class': unique[np.argmax(counts)]}

        node = {
            'leaf': False,
            'feature': best_feature,
            'gain': best_gain,
            'children': {}
        }

        feature_values = X[:, best_feature]
        unique_values = np.unique(feature_values)

        for value in unique_values:
            subset_mask = feature_values == value
            subset_X = X[subset_mask]
            subset_y = y[subset_mask]

            if len(subset_y) == 0:
                unique, counts = np.unique(y, return_counts=True)
                node['children'][value] = {'leaf': True, 'class': unique[np.argmax(counts)]}
            else:
                node['children'][value] = self._build_tree(subset_X, subset_y, depth + 1)

        return node

    def fit(self, X, y):
        """训练模型"""
        self.tree = self._build_tree(X, y)
        return self

    def predict_single(self, x, node=None):
        """预测单个样本"""
        if node is None:
            node = self.tree

        if node['leaf']:
            return node['class']

        feature_value = x[node['feature']]
        if feature_value in node['children']:
            return self.predict_single(x, node['children'][feature_value])
        else:
            return self._get_majority_class(node)

    def _get_majority_class(self, node):
        """获取节点的多数类"""
        classes = []

        def collect_classes(subnode):
            if subnode['leaf']:
                classes.append(subnode['class'])
            else:
                for child in subnode['children'].values():
                    collect_classes(child)

        collect_classes(node)
        if classes:
            return max(set(classes), key=classes.count)
        else:
            return 0

    def predict(self, X):
        """预测多个样本"""
        return np.array([self.predict_single(x) for x in X])


# 测试 ID3
def test_id3():
    # 生成样本数据
    np.random.seed(42)
    y = np.array([0] * 500 + [1] * 300 + [2] * 200)  # 0:香蕉, 1:橘子, 2:其他
    np.random.shuffle(y)

    def sample_feature(given_y, prob_list):
        return np.array([np.random.binomial(1, prob_list[yi]) for yi in given_y])

    X_long = sample_feature(y, [0.8, 0.0, 0.5])
    X_sweet = sample_feature(y, [0.7, 0.5, 0.75])
    X_yellow = sample_feature(y, [0.9, 1.0, 0.25])

    X = np.column_stack((X_long, X_sweet, X_yellow))
    feature_names = ['长条', '甜', '黄色']
    class_names = ['香蕉', '橘子', '其他']

    print("=== ID3 算法测试 ===")
    print(f"数据集形状: {X.shape}")

    # 训练 ID3 决策树
    id3_tree = ID3DecisionTree(max_depth=1)
    id3_tree.fit(X, y)

    # 显示信息增益
    print("\n各特征的信息增益:")
    for i, name in enumerate(feature_names):
        gain = id3_tree._information_gain(X, y, i)
        print(f"  {name}: {gain:.4f}")

    # 显示树结构
    if not id3_tree.tree['leaf']:
        feature_idx = id3_tree.tree['feature']
        print(f"\nID3树结构:")
        print(f"根节点分裂特征: {feature_names[feature_idx]}")
        print(f"信息增益: {id3_tree.tree['gain']:.4f}")

        for value, child in id3_tree.tree['children'].items():
            if child['leaf']:
                class_name = class_names[child['class']]
                print(f"  当 {feature_names[feature_idx]} = {value} -> 类别: {class_name}")

    # 预测新样本
    new_sample = np.array([[1, 1, 1]])  # 长条=1, 甜=1, 黄色=1
    prediction = id3_tree.predict(new_sample)
    class_name = class_names[prediction[0]]
    print(f"\n新样本预测: {class_name}")


if __name__ == "__main__":
    test_id3()