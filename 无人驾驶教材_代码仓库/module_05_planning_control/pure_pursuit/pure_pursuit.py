#!/usr/bin/env python3
"""
纯跟踪（Pure Pursuit）控制器
对应活页任务：RW-05-05 纯跟踪与 MPC 入门
功能：实现纯跟踪，在 S 弯参考轨迹上做横向控制，可视化转角
依赖：pip install numpy matplotlib
"""

# 导入数值计算库
import numpy as np
# 导入绘图库
import matplotlib.pyplot as plt


class PurePursuitController:
    """纯跟踪控制器"""

    def __init__(self, wheelbase=2.5, lookahead_gain=0.5):
        # 车辆轴距（米）
        self.wheelbase = wheelbase
        # 预瞄距离增益
        self.lookahead_gain = lookahead_gain

    def compute_steering(self, cx, cy, yaw, v):
        """
        计算前轮转角
        :param cx, cy: 参考轨迹坐标数组
        :param yaw: 当前航向角
        :param v: 当前速度
        :return: 转角 delta（弧度）, 预瞄距离 ld
        """
        # 动态预瞄距离：速度越快、看越远
        ld = np.clip(self.lookahead_gain * v, 5.0, 30.0)
        # 简化：按距离找预瞄点索引
        idx = int(ld / 2.0)
        idx = min(idx, len(cx) - 1)
        # 预瞄点坐标
        tx, ty = cx[idx], cy[idx]
        # 车辆到预瞄点的相对坐标
        dx = tx - cx[0]
        dy = ty - cy[0]
        # 预瞄角
        alpha = np.arctan2(dy, dx) - yaw
        # 纯跟踪公式：delta = atan(2·L·sin(α) / ld)
        delta = np.arctan(2.0 * self.wheelbase * np.sin(alpha) / ld)
        return delta, ld


if __name__ == '__main__':
    # 创建 S 弯参考轨迹
    s = np.linspace(0, 4 * np.pi, 200)
    cx = s * 10.0
    cy = 30 * np.sin(s * 0.5)
    # 航向角
    yaw = np.arctan2(np.diff(cy), np.diff(cx))
    # 恒定速度
    v = 15.0
    # 创建控制器
    pp = PurePursuitController(wheelbase=2.5, lookahead_gain=0.5)
    # 模拟车辆沿轨迹行驶
    steer_history, ld_history = [], []
    x_sim, y_sim = [cx[0]], [cy[0]]
    for i in range(len(cx) - 1):
        delta, ld = pp.compute_steering(cx, cy, yaw[i], v)
        steer_history.append(delta)
        ld_history.append(ld)
        # 简化车辆运动模型
        x_sim.append(x_sim[-1] + v * np.cos(yaw[i]) * 0.1)
        y_sim.append(y_sim[-1] + v * np.sin(yaw[i]) * 0.1)
    # 可视化
    fig, axes = plt.subplots(2, 1, figsize=(8, 8))
    axes[0].plot(cx, cy, 'k--', linewidth=1, label='参考轨迹')
    axes[0].plot(x_sim, y_sim, 'b-', linewidth=2, label='实际轨迹')
    axes[0].scatter([cx[0]], [cy[0]], c='green', s=100, marker='*', label='起点')
    axes[0].set_xlabel('x / m')
    axes[0].set_ylabel('y / m')
    axes[0].set_title('纯跟踪轨迹跟踪效果')
    axes[0].legend()
    axes[0].axis('equal')
    axes[0].grid(True)
    axes[1].plot(steer_history, 'r-', linewidth=2)
    axes[1].set_xlabel('时间步')
    axes[1].set_ylabel('转角 δ / rad')
    axes[1].set_title('前轮转角变化')
    axes[1].grid(True)
    plt.tight_layout()
    plt.savefig('pure_pursuit.png', dpi=150)
    plt.show()
