# -*- coding: utf-8 -*-
"""
人脸识别实验：三种模型对比分析
课程：机器学习从原理到应用
数据集：LFW (Labeled Faces in the Wild)
模型：决策树、支持向量机、随机森林
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import cv2
import os
from pathlib import Path
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report,
                             roc_curve, auc)
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.neighbors import KNeighborsClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
import warnings

warnings.filterwarnings('ignore')
from tqdm import tqdm

# 设置中文显示和图形样式
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")


def load_lfw_dataset(data_path, min_samples_per_person=10, max_persons=50, resize=(50, 50)):
    """
    加载LFW数据集

    参数:
    data_path: 数据集路径
    min_samples_per_person: 每人最少样本数
    max_persons: 最大人数限制
    resize: 调整图像大小

    返回:
    X: 特征矩阵
    y: 标签
    names: 人名列表
    """
    print("正在加载人脸数据集...")
    data_path = Path(data_path)

    # 收集所有图片路径
    image_paths = []
    labels = []
    person_names = []

    # 统计每个人的图片数量
    person_counts = {}

    for person_dir in tqdm(list(data_path.iterdir()), desc="扫描目录"):
        if person_dir.is_dir():
            images = list(person_dir.glob("*.jpg"))
            if len(images) >= min_samples_per_person:
                person_name = person_dir.name
                person_counts[person_name] = len(images)

    # 选择样本数量足够的前max_persons个人
    sorted_persons = sorted(person_counts.items(), key=lambda x: x[1], reverse=True)[:max_persons]
    selected_persons = [p[0] for p in sorted_persons]

    print(f"\n选择了 {len(selected_persons)} 个人，每人至少有 {min_samples_per_person} 张图片")

    # 加载图片数据
    all_images = []
    all_labels = []

    for idx, person_name in enumerate(tqdm(selected_persons, desc="加载图片")):
        person_dir = data_path / person_name
        images = list(person_dir.glob("*.jpg"))[:min_samples_per_person]  # 每人取相同数量

        for img_path in images:
            try:
                # 读取并预处理图片
                img = cv2.imread(str(img_path))
                if img is None:
                    continue

                # 转换为灰度图
                img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

                # 调整大小
                img_resized = cv2.resize(img_gray, resize)

                # 直方图均衡化增强对比度
                img_eq = cv2.equalizeHist(img_resized)

                # 归一化
                img_normalized = img_eq / 255.0

                all_images.append(img_normalized.flatten())
                all_labels.append(idx)

            except Exception as e:
                print(f"处理图片 {img_path} 时出错: {e}")
                continue

    X = np.array(all_images)
    y = np.array(all_labels)
    names = selected_persons

    print(f"\n数据集加载完成:")
    print(f"   总样本数: {X.shape[0]}")
    print(f"   特征维度: {X.shape[1]}")
    print(f"   类别数: {len(names)}")

    return X, y, names


def extract_hog_features(images, target_size=(64, 64)):
    """
    提取HOG（方向梯度直方图）特征
    """
    print("\n提取HOG特征...")
    hog_features = []

    # 创建HOG描述符
    win_size = target_size
    cell_size = (8, 8)
    block_size = (16, 16)
    block_stride = (8, 8)
    nbins = 9

    hog = cv2.HOGDescriptor(win_size, block_size, block_stride, cell_size, nbins)

    for img_flat in tqdm(images, desc="提取HOG"):
        img = img_flat.reshape(int(np.sqrt(len(img_flat))), -1)
        img_resized = cv2.resize(img, target_size)

        # 提取HOG特征
        hog_feature = hog.compute(img_resized.astype(np.uint8))
        if hog_feature is not None:
            hog_features.append(hog_feature.flatten())
        else:
            hog_features.append(np.zeros(1764))  # 如果提取失败，用零填充

    return np.array(hog_features)


def extract_lbp_features(images, radius=1, n_points=8):
    """
    提取LBP（局部二值模式）特征
    """
    print("\n提取LBP特征...")
    from skimage.feature import local_binary_pattern

    lbp_features = []

    for img_flat in tqdm(images, desc="提取LBP"):
        img = img_flat.reshape(int(np.sqrt(len(img_flat))), -1)
        img_resized = cv2.resize(img, (64, 64))

        # 计算LBP
        lbp = local_binary_pattern(img_resized, n_points, radius, method='uniform')

        # 计算直方图
        hist, _ = np.histogram(lbp.ravel(), bins=np.arange(0, n_points + 3), range=(0, n_points + 2))

        # 归一化
        hist = hist.astype("float")
        hist /= (hist.sum() + 1e-6)

        lbp_features.append(hist)

    return np.array(lbp_features)


def create_visualizations(X, y, names, output_dir="visualizations"):
    """
    创建数据可视化图表
    """
    os.makedirs(output_dir, exist_ok=True)

    # 1. 类别分布图
    plt.figure(figsize=(12, 6))
    unique, counts = np.unique(y, return_counts=True)
    plt.bar([names[i] for i in unique], counts)
    plt.title('每个类别的样本数量分布', fontsize=16)
    plt.xlabel('人物类别', fontsize=12)
    plt.ylabel('样本数量', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/class_distribution.png', dpi=300, bbox_inches='tight')

    # 2. 随机显示一些样本图片
    plt.figure(figsize=(15, 10))
    for i in range(min(20, len(X))):
        plt.subplot(4, 5, i + 1)
        img_size = int(np.sqrt(X.shape[1]))
        img = X[i].reshape(img_size, img_size)
        plt.imshow(img, cmap='gray')
        plt.title(f'{names[y[i]]}', fontsize=9)
        plt.axis('off')
    plt.suptitle('人脸样本示例', fontsize=16)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/sample_faces.png', dpi=300, bbox_inches='tight')

    # 3. 使用PCA可视化数据分布
    print("\n使用PCA进行数据可视化...")
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X)

    plt.figure(figsize=(12, 10))
    scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=y, cmap='tab20', alpha=0.6)
    plt.title('PCA降维可视化 (前2个主成分)', fontsize=16)
    plt.xlabel('第一主成分')
    plt.ylabel('第二主成分')

    # 创建图例（只显示前10个类别）
    handles, labels = scatter.legend_elements()
    legend_labels = [names[i] for i in np.unique(y)[:10]]
    plt.legend(handles[:10], legend_labels, title="人物", bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/pca_visualization.png', dpi=300, bbox_inches='tight')

    return X_pca


def main():
    print("=" * 60)
    print("人脸识别实验：三种模型对比分析")
    print("=" * 60)

    # 数据集路径
    data_path = r"D:\C\date\lfw-funneled\lfw_funneled"

    # 1. 加载数据集
    X, y, names = load_lfw_dataset(data_path,
                                   min_samples_per_person=10,
                                   max_persons=30,
                                   resize=(64, 64))

    if len(X) == 0:
        print("错误：没有加载到任何数据！请检查数据路径。")
        return

    # 2. 特征提取（选择一种或多种）
    print("\n选择特征提取方法:")
    print("1. 原始像素特征")
    print("2. HOG特征")
    print("3. LBP特征")
    print("4. 多种特征融合")

    choice = 2  # 可以根据需要修改

    if choice == 1:
        # 使用原始像素特征
        X_features = X
        feature_type = "原始像素"
    elif choice == 2:
        # 提取HOG特征
        X_features = extract_hog_features(X)
        feature_type = "HOG"
    elif choice == 3:
        # 提取LBP特征
        X_features = extract_lbp_features(X)
        feature_type = "LBP"
    else:
        # 特征融合
        hog_features = extract_hog_features(X)
        lbp_features = extract_lbp_features(X)
        X_features = np.hstack([X, hog_features, lbp_features])
        feature_type = "融合特征"

    print(f"\n使用的特征类型: {feature_type}")
    print(f"特征维度: {X_features.shape[1]}")

    # 3. 数据可视化
    create_visualizations(X, y, names)

    # 4. 数据预处理
    print("\n3. 数据预处理:")

    # 降维处理（避免维度灾难）
    n_components = min(100, X_features.shape[1], X_features.shape[0])
    pca = PCA(n_components=n_components, random_state=42)
    X_reduced = pca.fit_transform(X_features)

    print(f"   PCA降维后维度: {X_reduced.shape[1]}")
    print(f"   累计方差解释率: {pca.explained_variance_ratio_.sum():.2%}")

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X_reduced, y, test_size=0.3, random_state=42, stratify=y
    )

    # 特征标准化
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print(f"   训练集大小: {X_train.shape[0]} 个样本")
    print(f"   测试集大小: {X_test.shape[0]} 个样本")

    # 5. 模型定义
    print("\n4. 模型定义和训练:")

    models = {
        '决策树': DecisionTreeClassifier(max_depth=10, random_state=42),
        '支持向量机': SVC(kernel='rbf', C=1.0, gamma='scale', probability=True, random_state=42),
        '随机森林': RandomForestClassifier(n_estimators=100, max_depth=10,
                                           random_state=42, n_jobs=-1),
        'K近邻': KNeighborsClassifier(n_neighbors=5, n_jobs=-1),
        'LDA': LDA()
    }

    # 存储结果
    results = {}

    # 创建评估结果可视化
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.ravel()

    # 6. 模型训练和评估
    for idx, (model_name, model) in enumerate(models.items()):
        print(f"\n   {model_name}:")
        print(f"   {'-' * 30}")

        # 训练模型
        model.fit(X_train_scaled, y_train)

        # 预测
        y_pred = model.predict(X_test_scaled)
        y_pred_prob = model.predict_proba(X_test_scaled) if hasattr(model, "predict_proba") else None

        # 计算评估指标
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

        print(f"     准确率: {accuracy:.4f}")
        print(f"     精确率: {precision:.4f}")
        print(f"     召回率: {recall:.4f}")
        print(f"     F1分数: {f1:.4f}")

        # 交叉验证
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, n_jobs=-1)
        print(f"     交叉验证平均分: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")

        # 保存结果
        results[model_name] = {
            'model': model,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'y_pred': y_pred,
            'y_true': y_test
        }

        # 绘制混淆矩阵
        if idx < len(axes):
            ax = axes[idx]
            cm = confusion_matrix(y_test, y_pred)

            # 只显示前10个类别的混淆矩阵
            if cm.shape[0] > 10:
                cm_display = cm[:10, :10]
                display_names = names[:10]
            else:
                cm_display = cm
                display_names = names[:len(np.unique(y_test))]

            sns.heatmap(cm_display, annot=True, fmt='d', cmap='Blues', ax=ax,
                        xticklabels=display_names, yticklabels=display_names)
            ax.set_xlabel('预测标签')
            ax.set_ylabel('真实标签')
            ax.set_title(f'{model_name}', fontsize=12)
            ax.tick_params(axis='x', rotation=45)
            ax.tick_params(axis='y', rotation=0)

    # 隐藏多余的子图
    for i in range(len(models), len(axes)):
        axes[i].axis('off')

    plt.suptitle('模型混淆矩阵对比', fontsize=16, y=1.02)
    plt.tight_layout()
    plt.savefig('confusion_matrices_faces.png', dpi=300, bbox_inches='tight')

    # 7. 模型对比分析
    print("\n5. 模型对比分析:")
    print("-" * 50)

    # 创建对比表格
    comparison_df = pd.DataFrame({
        '模型': list(results.keys()),
        '准确率': [results[m]['accuracy'] for m in results],
        '精确率': [results[m]['precision'] for m in results],
        '召回率': [results[m]['recall'] for m in results],
        'F1分数': [results[m]['f1'] for m in results],
        '交叉验证平均分': [results[m]['cv_mean'] for m in results],
        '交叉验证标准差': [results[m]['cv_std'] for m in results]
    })

    print("\n模型性能对比表:")
    print(comparison_df.to_string(index=False))

    # 可视化模型性能对比
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    # 柱状图对比
    ax1 = axes[0]
    metrics = ['准确率', '精确率', '召回率', 'F1分数']
    x = np.arange(len(metrics))
    width = 0.15

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

    for i, (model_name, result) in enumerate(results.items()):
        if i >= 5:  # 最多显示5个模型
            break
        values = [result['accuracy'], result['precision'],
                  result['recall'], result['f1']]
        ax1.bar(x + i * width - width * 2, values, width, label=model_name, color=colors[i])

    ax1.set_xlabel('评估指标', fontsize=12)
    ax1.set_ylabel('得分', fontsize=12)
    ax1.set_title('模型性能对比', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics)
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.grid(True, alpha=0.3)

    # 准确率对比图
    ax2 = axes[1]
    model_names = list(results.keys())
    accuracies = [results[m]['accuracy'] for m in model_names]
    cv_means = [results[m]['cv_mean'] for m in model_names]
    cv_stds = [results[m]['cv_std'] for m in model_names]

    x_pos = np.arange(len(model_names))

    ax2.bar(x_pos - 0.2, accuracies, 0.4, label='测试集准确率', alpha=0.8)
    ax2.bar(x_pos + 0.2, cv_means, 0.4, label='交叉验证平均分', alpha=0.8, yerr=cv_stds, capsize=5)

    ax2.set_xlabel('模型', fontsize=12)
    ax2.set_ylabel('得分', fontsize=12)
    ax2.set_title('模型准确率对比', fontsize=14)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(model_names, rotation=45, ha='right')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('model_comparison_faces.png', dpi=300, bbox_inches='tight')

    # 8. 特征重要性分析（针对树模型）
    print("\n6. 特征重要性分析:")

    # 分析PCA主成分的重要性
    plt.figure(figsize=(12, 6))

    # 前20个主成分的方差贡献
    plt.subplot(1, 2, 1)
    n_components_to_show = min(20, len(pca.explained_variance_ratio_))
    plt.bar(range(1, n_components_to_show + 1),
            pca.explained_variance_ratio_[:n_components_to_show])
    plt.xlabel('主成分序号')
    plt.ylabel('方差解释率')
    plt.title('前20个主成分的方差解释率')
    plt.grid(True, alpha=0.3)

    # 累计方差解释率
    plt.subplot(1, 2, 2)
    cumulative_variance = np.cumsum(pca.explained_variance_ratio_)
    plt.plot(range(1, len(cumulative_variance) + 1), cumulative_variance, 'b-')
    plt.xlabel('主成分数量')
    plt.ylabel('累计方差解释率')
    plt.title('累计方差解释率曲线')
    plt.grid(True, alpha=0.3)
    plt.axhline(y=0.95, color='r', linestyle='--', alpha=0.5, label='95%解释率')
    plt.legend()

    plt.tight_layout()
    plt.savefig('pca_analysis.png', dpi=300, bbox_inches='tight')

    # 9. 错误分析
    print("\n7. 错误分析:")

    # 找出最佳模型
    best_model_name = max(results, key=lambda x: results[x]['accuracy'])
    best_result = results[best_model_name]

    # 分析错误分类的样本
    y_pred_best = best_result['y_pred']
    y_true_best = best_result['y_true']

    errors = y_pred_best != y_true_best
    error_indices = np.where(errors)[0]

    if len(error_indices) > 0:
        print(f"\n最佳模型 {best_model_name} 的错误分类分析:")
        print(f"总错误数: {len(error_indices)} / {len(y_true_best)}")

        # 显示一些错误分类的样本
        plt.figure(figsize=(15, 8))
        n_errors_to_show = min(10, len(error_indices))

        for i, idx in enumerate(error_indices[:n_errors_to_show]):
            plt.subplot(2, 5, i + 1)

            # 获取原始测试集索引
            original_idx = np.where(y_test == y_true_best[idx])[0][0]
            img_idx = original_idx % len(X)  # 获取对应的原始图片索引

            img_size = int(np.sqrt(X.shape[1]))
            img = X[img_idx].reshape(img_size, img_size)

            plt.imshow(img, cmap='gray')
            plt.title(f'真: {names[y_true_best[idx]]}\n预: {names[y_pred_best[idx]]}',
                      fontsize=9, color='red')
            plt.axis('off')

        plt.suptitle(f'{best_model_name}模型的错误分类示例', fontsize=16)
        plt.tight_layout()
        plt.savefig('error_analysis.png', dpi=300, bbox_inches='tight')

    # 10. 实验总结
    print("\n" + "=" * 60)
    print("实验总结")
    print("=" * 60)

    print(f"\n数据集信息:")
    print(f"   人物数量: {len(names)}")
    print(f"   总样本数: {len(X)}")
    print(f"   特征维度: {X_features.shape[1]}")
    print(f"   降维后维度: {X_reduced.shape[1]}")
    print(f"   特征类型: {feature_type}")

    print(f"\n最佳模型: {best_model_name}")
    print(f"最佳准确率: {best_result['accuracy']:.4f}")
    print(f"最佳F1分数: {best_result['f1']:.4f}")

    print("\n实验结论:")
    print("1. 人脸识别是一个具有挑战性的多分类问题")
    print("2. 不同的特征提取方法对结果有显著影响")
    print("3. 由于人脸图像维度高，降维处理是必要的")
    print("4. 不同模型在人脸识别任务上表现差异明显")

    print("\n建议:")
    print("1. 对于人脸识别，建议使用深度学习模型（如CNN）以获得更好效果")
    print("2. 可以尝试更多的人脸特征提取方法（如SIFT、DeepFace等）")
    print("3. 增加训练数据量可以显著提高模型性能")
    print("4. 考虑使用数据增强技术来扩充训练集")

    # 保存结果到文件
    comparison_df.to_csv('face_recognition_results.csv', index=False, encoding='utf-8-sig')

    # 保存详细的分类报告
    with open('detailed_classification_report.txt', 'w', encoding='utf-8') as f:
        f.write("人脸识别实验详细报告\n")
        f.write("=" * 50 + "\n\n")

        for model_name, result in results.items():
            f.write(f"\n{model_name}模型:\n")
            f.write("-" * 30 + "\n")
            f.write(classification_report(result['y_true'], result['y_pred'],
                                          target_names=names[:len(np.unique(y_test))]))

    print("\n结果已保存:")
    print("- face_recognition_results.csv (详细结果)")
    print("- detailed_classification_report.txt (详细分类报告)")
    print("- 多张可视化图表 (PNG格式)")

    plt.show()


if __name__ == "__main__":
    main()