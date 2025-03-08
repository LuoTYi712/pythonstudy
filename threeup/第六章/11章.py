from sklearn.datasets import fetch_lfw_people
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import numpy as np

# 1. 加载LFW人脸数据集
lfw_people = fetch_lfw_people(min_faces_per_person=70, resize=0.4)
X = lfw_people.data

# 2. 数据降维（用于可视化和部分聚类操作）
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X)

# 3. K-Means聚类
# 使用肘部法则确定n_clusters
inertias = []
range_n_clusters = range(1, 15)
for n_clusters in range_n_clusters:
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    kmeans.fit(X_pca)  # 在降维数据上计算以快速确定n_clusters
    inertias.append(kmeans.inertia_)

plt.plot(range_n_clusters, inertias, 'b-')
plt.xlabel('Number of clusters')
plt.ylabel('Inertia')
plt.title('Elbow Method For Optimal k')
plt.show()

# 根据肘部法则图选择n_clusters，这里假设选择n_clusters = 10
n_clusters = 10
kmeans = KMeans(n_clusters=n_clusters, random_state=42)
kmeans.fit(X_pca)  # 在降维数据上聚类，便于可视化
kmeans_labels = kmeans.labels_

# 可视化K-Means聚类结果
plt.figure(figsize=(10, 8))
for i in range(n_clusters):
    cluster_points = X_pca[kmeans_labels == i]
    plt.scatter(cluster_points[:, 0], cluster_points[:, 1], label=f'Cluster {i}')
plt.xlabel('First Principal Component')
plt.ylabel('Second Principal Component')
plt.title('K-Means Clustering on LFW Faces')
plt.legend()
plt.show()

# 4. 层次聚类
# 选择链接方法为ward，并指定簇的数量为10
hierarchical = AgglomerativeClustering(n_clusters=10, linkage='ward')
hierarchical.fit(X_pca)
hierarchical_labels = hierarchical.labels_

# 可视化层次聚类结果
plt.figure(figsize=(10, 8))
for i in range(10):
    cluster_points = X_pca[hierarchical_labels == i]
    plt.scatter(cluster_points[:, 0], cluster_points[:, 1], label=f'Cluster {i}')
plt.xlabel('First Principal Component')
plt.ylabel('Second Principal Component')
plt.title('Hierarchical Clustering on LFW Faces')
plt.legend()
plt.show()

# 5. DBSCAN聚类
# 通过尝试不同的eps和min_samples值，这里假设选择eps = 0.5, min_samples = 5
dbscan = DBSCAN(eps=0.5, min_samples=5)
dbscan.fit(X_pca)
dbscan_labels = dbscan.labels_

# 可视化DBSCAN聚类结果
plt.figure(figsize=(10, 8))
unique_labels = set(dbscan_labels)
colors = [plt.cm.Spectral(each) for each in np.linspace(0, 1, len(unique_labels))]
for k, col in zip(unique_labels, colors):
    if k == -1:
        col = [0, 0, 0, 1]  # 噪声点用黑色表示
    class_member_mask = (dbscan_labels == k)
    cluster_points = X_pca[class_member_mask]
    plt.scatter(cluster_points[:, 0], cluster_points[:, 1], c=[col], label=f'Cluster {k}')
plt.xlabel('First Principal Component')
plt.ylabel('Second Principal Component')
plt.title('DBSCAN Clustering on LFW Faces')
plt.legend()
plt.show()