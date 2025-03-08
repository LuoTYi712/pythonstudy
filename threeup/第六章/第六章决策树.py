import numpy as np
from math import log2


class C45DecisionTree:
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

    def _split_info(self, feature_values):
        """计算分裂信息（Split Information）"""
        unique_values, counts = np.unique(feature_values, return_counts=True)
        n = len(feature_values)
        split_info = 0.0
        for count in counts:
            p = count / n
            split_info -= p * log2(p)
        return split_info

    def _information_gain_ratio(self, X, y, feature_idx):
        """计算信息增益率"""
        n = len(y)
        base_entropy = self._entropy(y)

        # 获取特征值
        feature_values = X[:, feature_idx]
        unique_values = np.unique(feature_values)

        # 计算条件熵
        conditional_entropy = 0.0
        for value in unique_values:
            subset_mask = feature_values == value
            subset_y = y[subset_mask]
            if len(subset_y) > 0:
                weight = len(subset_y) / n
                conditional_entropy += weight * self._entropy(subset_y)

        # 信息增益
        information_gain = base_entropy - conditional_entropy

        # 分裂信息
        split_info = self._split_info(feature_values)

        # 增益率（避免除0）
        if split_info == 0:
            return 0
        gain_ratio = information_gain / split_info

        return gain_ratio

    def _find_best_split(self, X, y):
        """找到最佳分裂特征"""
        best_gain_ratio = -1
        best_feature = None
        n_features = X.shape[1]

        for feature_idx in range(n_features):
            gain_ratio = self._information_gain_ratio(X, y, feature_idx)
            if gain_ratio > best_gain_ratio:
                best_gain_ratio = gain_ratio
                best_feature = feature_idx

        return best_feature, best_gain_ratio

    def _build_tree(self, X, y, depth=0):
        """递归构建决策树"""
        # 终止条件
        if depth >= self.max_depth or len(np.unique(y)) == 1:
            # 返回叶节点（多数类）
            unique, counts = np.unique(y, return_counts=True)
            return {'leaf': True, 'class': unique[np.argmax(counts)]}

        # 找到最佳分裂特征
        best_feature, best_gain_ratio = self._find_best_split(X, y)

        if best_feature is None:
            unique, counts = np.unique(y, return_counts=True)
            return {'leaf': True, 'class': unique[np.argmax(counts)]}

        # 构建节点
        node = {
            'leaf': False,
            'feature': best_feature,
            'gain_ratio': best_gain_ratio,
            'children': {}
        }

        # 递归构建子树
        feature_values = X[:, best_feature]
        unique_values = np.unique(feature_values)

        for value in unique_values:
            subset_mask = feature_values == value
            subset_X = X[subset_mask]
            subset_y = y[subset_mask]

            if len(subset_y) == 0:
                # 如果子集为空，创建叶节点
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
            # 如果遇到未见过的特征值，返回当前节点的多数类
            return self._get_majority_class(node)

    def _get_majority_class(self, node):
        """获取节点的多数类（用于处理未见过的特征值）"""
        # 遍历所有子节点找到多数类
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
            return 0  # 默认返回第一类

    def predict(self, X):
        """预测多个样本"""
        return np.array([self.predict_single(x) for x in X])


def generate_sample_data():
    """根据题目数据生成样本数据"""
    np.random.seed(42)

    # 类别：0-香蕉, 1-橘子, 2-其他
    n_samples = 1000
    y = np.array([0] * 500 + [1] * 300 + [2] * 200)
    np.random.shuffle(y)

    def sample_feature(given_y, prob_list):
        return np.array([np.random.binomial(1, prob_list[yi]) for yi in given_y])

    # 特征：长条, 甜, 黄色
    X_long = sample_feature(y, [0.8, 0.0, 0.5])  # P(长条|类别)
    X_sweet = sample_feature(y, [0.7, 0.5, 0.75])  # P(甜|类别)
    X_yellow = sample_feature(y, [0.9, 1.0, 0.25])  # P(黄色|类别)

    X = np.column_stack((X_long, X_sweet, X_yellow))

    return X, y


def manual_calculation():
    """手动计算各特征的信息增益率（验证用）"""
    print("=== 手动计算信息增益率 ===")

    # 总样本数
    n_total = 1000
    # 类别分布
    class_dist = [500, 300, 200]  # 香蕉, 橘子, 其他

    # 计算总熵
    total_entropy = 0
    for count in class_dist:
        p = count / n_total
        total_entropy -= p * log2(p)
    print(f"总熵: {total_entropy:.4f}")

    # 特征1: 长条
    # 长条=1: 500个 (香蕉400, 橘子0, 其他100)
    # 长条=0: 500个 (香蕉100, 橘子300, 其他100)

    # 条件熵
    p_long_1 = 500 / n_total
    p_long_0 = 500 / n_total

    # 长条=1的熵
    dist_long_1 = [400, 0, 100]
    entropy_long_1 = 0
    for count in dist_long_1:
        if count > 0:
            p = count / 500
            entropy_long_1 -= p * log2(p)

    # 长条=0的熵
    dist_long_0 = [100, 300, 100]
    entropy_long_0 = 0
    for count in dist_long_0:
        p = count / 500
        entropy_long_0 -= p * log2(p)

    conditional_entropy_long = p_long_1 * entropy_long_1 + p_long_0 * entropy_long_0
    info_gain_long = total_entropy - conditional_entropy_long
    split_info_long = - (0.5 * log2(0.5) + 0.5 * log2(0.5))
    gain_ratio_long = info_gain_long / split_info_long

    print(f"\n特征 '长条':")
    print(f"  信息增益: {info_gain_long:.4f}")
    print(f"  分裂信息: {split_info_long:.4f}")
    print(f"  增益率: {gain_ratio_long:.4f}")

    # 特征2: 甜
    # 甜=1: 650个 (香蕉350, 橘子150, 其他150)
    # 甜=0: 350个 (香蕉150, 橘子150, 其他50)

    p_sweet_1 = 650 / n_total
    p_sweet_0 = 350 / n_total

    # 甜=1的熵
    dist_sweet_1 = [350, 150, 150]
    entropy_sweet_1 = 0
    for count in dist_sweet_1:
        p = count / 650
        entropy_sweet_1 -= p * log2(p)

    # 甜=0的熵
    dist_sweet_0 = [150, 150, 50]
    entropy_sweet_0 = 0
    for count in dist_sweet_0:
        p = count / 350
        entropy_sweet_0 -= p * log2(p)

    conditional_entropy_sweet = p_sweet_1 * entropy_sweet_1 + p_sweet_0 * entropy_sweet_0
    info_gain_sweet = total_entropy - conditional_entropy_sweet
    split_info_sweet = - (0.65 * log2(0.65) + 0.35 * log2(0.35))
    gain_ratio_sweet = info_gain_sweet / split_info_sweet

    print(f"\n特征 '甜':")
    print(f"  信息增益: {info_gain_sweet:.4f}")
    print(f"  分裂信息: {split_info_sweet:.4f}")
    print(f"  增益率: {gain_ratio_sweet:.4f}")

    # 特征3: 黄色
    # 黄色=1: 800个 (香蕉450, 橘子300, 其他50)
    # 黄色=0: 200个 (香蕉50, 橘子0, 其他150)

    p_yellow_1 = 800 / n_total
    p_yellow_0 = 200 / n_total

    # 黄色=1的熵
    dist_yellow_1 = [450, 300, 50]
    entropy_yellow_1 = 0
    for count in dist_yellow_1:
        p = count / 800
        entropy_yellow_1 -= p * log2(p)

    # 黄色=0的熵
    dist_yellow_0 = [50, 0, 150]
    entropy_yellow_0 = 0
    for count in dist_yellow_0:
        if count > 0:
            p = count / 200
            entropy_yellow_0 -= p * log2(p)

    conditional_entropy_yellow = p_yellow_1 * entropy_yellow_1 + p_yellow_0 * entropy_yellow_0
    info_gain_yellow = total_entropy - conditional_entropy_yellow
    split_info_yellow = - (0.8 * log2(0.8) + 0.2 * log2(0.2))
    gain_ratio_yellow = info_gain_yellow / split_info_yellow

    print(f"\n特征 '黄色':")
    print(f"  信息增益: {info_gain_yellow:.4f}")
    print(f"  分裂信息: {split_info_yellow:.4f}")
    print(f"  增益率: {gain_ratio_yellow:.4f}")

    return gain_ratio_long, gain_ratio_sweet, gain_ratio_yellow


# 主程序
if __name__ == "__main__":
    # 手动计算验证
    gr_long, gr_sweet, gr_yellow = manual_calculation()

    # 生成样本数据
    X, y = generate_sample_data()
    feature_names = ['长条', '甜', '黄色']

    print(f"\n=== C4.5 算法实现 ===")
    print(f"数据集形状: {X.shape}")
    print(f"类别分布: 香蕉={np.sum(y == 0)}, 橘子={np.sum(y == 1)}, 其他={np.sum(y == 2)}")

    # 训练 C4.5 决策树（深度为1）
    c45_tree = C45DecisionTree(max_depth=1)
    c45_tree.fit(X, y)

    # 输出树结构
    print(f"\n决策树结构:")
    if not c45_tree.tree['leaf']:
        feature_idx = c45_tree.tree['feature']
        print(f"根节点分裂特征: {feature_names[feature_idx]} (索引{feature_idx})")
        print(f"增益率: {c45_tree.tree['gain_ratio']:.4f}")

        for value, child in c45_tree.tree['children'].items():
            if child['leaf']:
                class_name = ['香蕉', '橘子', '其他'][child['class']]
                print(f"  当 {feature_names[feature_idx]} = {value} -> 类别: {class_name}")

    # 预测新样本
    new_sample = np.array([[1, 1, 1]])  # 长条=1, 甜=1, 黄色=1
    prediction = c45_tree.predict(new_sample)
    class_name = ['香蕉', '橘子', '其他'][prediction[0]]
    print(f"\n新样本预测: {class_name}")

    # 与手动计算比较
    print(f"\n=== 验证结果 ===")
    print(f"手动计算增益率 - 长条: {gr_long:.4f}, 甜: {gr_sweet:.4f}, 黄色: {gr_yellow:.4f}")
    print("C4.5选择增益率最大的特征进行分裂")

    # 显示各特征的实际增益率
    print(f"\n=== 各特征增益率 ===")
    for i, name in enumerate(feature_names):
        gain_ratio = c45_tree._information_gain_ratio(X, y, i)
        print(f"{name}: {gain_ratio:.4f}")