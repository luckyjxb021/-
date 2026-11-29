#!/usr/bin/env python3
"""
五次多项式轨迹生成 + 贝塞尔曲线
对应活页任务：RW-05-03 轨迹规划与平滑
依赖：pip install numpy matplotlib
"""

# 导入 numpy 数值计算库
import numpy as np
# 导入 matplotlib 绘图库
import matplotlib.pyplot as plt


def quintic_poly(x0, x1, v0, v1, a0, a1, T):
    """
    求解五次多项式系数
    x(t) = a0 + a1*t + a2*t² + a3*t³ + a4*t⁴ + a5*t⁵
    6 个边界条件（起点/终点的位置、速度、加速度）→ 6 个系数
    """
    # 构建系数矩阵 A（6×6）
    A = np.array([
        [1, 0, 0, 0, 0, 0],
        [1, T, T**2, T**3, T**4, T**5],
        [0, 1, 0, 0, 0, 0],
        [0, 1, 2*T, 3*T**2, 4*T**3, 5*T**4],
        [0, 0, 2, 0, 0, 0],
        [0, 0, 2, 6*T, 12*T**2, 20*T**3]
    ])
    b = np.array([x0, x1, v0, v1, a0, a1])
    coeffs = np.linalg.solve(A, b)
    return coeffs


def eval_quintic(coeffs, t):
    """给定系数和时间 t，计算位置 x(t)"""
    return sum(c * t**i for i, c in enumerate(coeffs))


def bezier_curve(P0, P1, P2, P3, n=100):
    """
    三次贝塞尔曲线
    B(t) = (1-t)³P0 + 3(1-t)²tP1 + 3(1-t)t²P2 + t³P3
    """
    t = np.linspace(0, 1, n)
    B = (1 - t)**3 * P0[:, None] + \
        3 * (1 - t)**2 * t * P1[:, None] + \
        3 * (1 - t) * t**2 * P2[:, None] + \
        t**3 * P3[:, None]
    return B.T


if __name__ == '__main__':
    # ---- 五次多项式 ----
    x0, x1 = 0.0, 50.0    # 起点 0m，终点 50m
    v0, v1 = 0.0, 0.0     # 起止速度都为 0
    a0, a1 = 0.0, 0.0     # 起止加速度为 0
    T = 5.0                # 总时长 5 秒
    coeffs = quintic_poly(x0, x1, v0, v1, a0, a1, T)
    print(f'五次多项式系数: {coeffs}')
    t_vals = np.linspace(0, T, 101)
    x_vals = [eval_quintic(coeffs, t) for t in t_vals]
    v_vals = np.diff(x_vals) / np.diff(t_vals)
    a_vals = np.diff(v_vals) / np.diff(t_vals[1:])
    # 可视化
    fig, axes = plt.subplots(3, 1, figsize=(8, 8))
    axes[0].plot(t_vals, x_vals, 'b-', linewidth=2)
    axes[0].set_ylabel('位置 x / m')
    axes[0].set_title('五次多项式轨迹（位置、速度、加速度）')
    axes[0].grid(True)
    axes[1].plot(t_vals[1:], v_vals, 'g-', linewidth=2)
    axes[1].set_ylabel('速度 v / m/s')
    axes[1].grid(True)
    axes[2].plot(t_vals[2:], a_vals, 'r-', linewidth=2)
    axes[2].set_ylabel('加速度 a / m/s²')
    axes[2].set_xlabel('时间 t / s')
    axes[2].grid(True)
    plt.tight_layout()
    plt.savefig('quintic_trajectory.png', dpi=150)
    plt.show()

    # ---- 贝塞尔曲线 ----
    P0 = np.array([0.0, 0.0])
    P1 = np.array([5.0, 15.0])
    P2 = np.array([15.0, -5.0])
    P3 = np.array([20.0, 0.0])
    curve = bezier_curve(P0, P1, P2, P3)
    plt.figure(figsize=(8, 6))
    plt.plot(curve[:, 0], curve[:, 1], 'b-', linewidth=3, label='贝塞尔曲线')
    plt.scatter([P0[0], P1[0], P2[0], P3[0]], [P0[1], P1[1], P2[1], P3[1]],
                c='red', s=100, zorder=5)
    plt.plot([P0[0], P1[0], P2[0], P3[0]], [P0[1], P1[1], P2[1], P3[1]],
             'r--', alpha=0.5, label='控制多边形')
    plt.title('三次贝塞尔曲线')
    plt.xlabel('x / m')
    plt.ylabel('y / m')
    plt.axis('equal')
    plt.grid(True)
    plt.legend()
    plt.savefig('bezier_trajectory.png', dpi=150)
    plt.show()
