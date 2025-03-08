import matplotlib
matplotlib.use('TkAgg')  # 切换后端
import numpy as np
import matplotlib.pyplot as plt

def gradient_descent(alpha, initial_x, num_iterations):
    x = initial_x
    x_history = [x]
    for _ in range(num_iterations):
        gradient = 2 * x
        x = x - alpha * gradient
        x_history.append(x)
    return x_history

# 不同学习率
learning_rates = [0.1, 0.3, 0.9]
initial_x = 10
num_iterations = 20

plt.figure(figsize=(10, 6))
for alpha in learning_rates:
    x_history = gradient_descent(alpha, initial_x, num_iterations)
    plt.plot(x_history, label=f'alpha = {alpha}', marker='o')

plt.xlabel('Iteration')
plt.ylabel('x')
plt.title('Gradient Descent for f(x) = x2')
plt.legend()
plt.grid(True)
plt.savefig('gradient_descent.png')  # 可选：保存图像
plt.show()