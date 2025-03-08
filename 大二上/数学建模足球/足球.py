import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('TkAgg')  # 这里指定了使用 TkAgg 后端哦~
# 威胁函数参数
alpha, beta = 0.7, 0.3

# 球门宽度和场地边界
goal_width = 7.32
field_length = 104
field_width = 69

# 威胁函数定义
def threat_function(x, y):
    theta = np.arctan(goal_width / (2 * y)) if y > 0 else 0
    d = np.sqrt(x**2 + y**2)
    return alpha * (theta / np.pi) + beta * (1 / d)

# 构建场地网格
x = np.linspace(-goal_width/2, goal_width/2, 100)
y = np.linspace(0, field_length, 100)
X, Y = np.meshgrid(x, y)
Z = np.vectorize(threat_function)(X, Y)

# 绘制热力图
plt.figure(figsize=(10, 6))
plt.contourf(X, Y, Z, levels=50, cmap='coolwarm')
plt.colorbar(label="Threat Level")
plt.xlabel("X (m)")
plt.ylabel("Y (m)")
plt.title("Danger Zones in Front of Goal")
plt.show()
