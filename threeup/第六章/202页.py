# 导入必要的库
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_files
from PIL import Image

# --------------------------
# 1. 解决中文显示问题（强制使用默认字体，避免中文报错）
# --------------------------
plt.rcParams["font.family"] = "sans-serif"  # 使用默认无衬线字体
plt.rcParams['axes.unicode_minus'] = False  # 确保负号正常显示


# 2. 加载本地数据集函数
def load_lfw_local(lfw_dir, min_faces_per_person=70, resize=0.4):
    dataset = load_files(lfw_dir, load_content=False)
    image_paths = dataset.filenames
    target = dataset.target
    target_names = dataset.target_names

    # 筛选有效人物
    unique_classes, class_counts = np.unique(target, return_counts=True)
    valid_class_indices = unique_classes[class_counts >= min_faces_per_person]

    if len(valid_class_indices) == 0:
        raise ValueError("请降低min_faces_per_person值（例如改为50）")

    # 筛选有效样本并重新映射标签
    valid_mask = np.isin(target, valid_class_indices)
    X_paths = image_paths[valid_mask]
    y_raw = target[valid_mask]

    class_mapping = {cls: i for i, cls in enumerate(valid_class_indices)}
    y = np.array([class_mapping[cls] for cls in y_raw])
    target_names = [target_names[cls] for cls in valid_class_indices]

    # 读取图片
    X = []
    for path in X_paths:
        try:
            img = Image.open(path).convert('L')
            w, h = img.size
            img = img.resize((int(w * resize), int(h * resize)), Image.LANCZOS)
            X.append(np.array(img).flatten())
        except Exception as e:
            print(f"跳过损坏的图片：{path}，错误：{e}")

    return np.array(X), y, np.array(target_names)


# 3. 加载数据集（使用你的路径）
X, y, target_names = load_lfw_local(
    lfw_dir="D:\\C\\date\\lfw-funneled\\lfw_funneled",
    min_faces_per_person=70,
    resize=0.4
)
n_classes = target_names.shape[0]

print(f"数据集规模：样本数={X.shape[0]}, 特征数={X.shape[1]}, 人物数={n_classes}")
print(f"人物列表：{target_names}")

# 4. PCA降维
pca = PCA(n_components=2, random_state=42)
X_pca = pca.fit_transform(X)

# 5. 可视化（彻底解决后端问题）
plt.figure(figsize=(10, 8))

# 生成颜色（不依赖get_cmap）
colors = plt.cm.tab10(np.linspace(0, 1, n_classes))

for i, target_name in enumerate(target_names):
    idx = (y == i)
    plt.scatter(
        X_pca[idx, 0],
        X_pca[idx, 1],
        label=target_name,
        color=colors[i],
        alpha=0.7
    )

# 标题和标签用英文避免中文问题（如果必须中文，后续可手动调整）
plt.title("LFW Face Dataset PCA Visualization (Top 2 Components)", fontsize=14)
plt.xlabel(f"1st Principal Component ({pca.explained_variance_ratio_[0]:.2%})", fontsize=12)
plt.ylabel(f"2nd Principal Component ({pca.explained_variance_ratio_[1]:.2%})", fontsize=12)
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()

# --------------------------
# 2. 解决绘图后端错误（强制使用Qt5后端）
# --------------------------
try:
    plt.switch_backend('Qt5Agg')  # 使用Qt5后端（兼容性强）
except:
    plt.switch_backend('TkAgg')  # 备选Tkinter后端
plt.show()