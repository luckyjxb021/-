#!/usr/bin/env python3
"""
PID 控制器
对应活页任务：RW-05-04 PID 控制
功能：实现 PID 控制器，模拟纵向速度控制
依赖：pip install numpy matplotlib
"""

# 导入数值计算库
import numpy as np
# 导入绘图库
import matplotlib.pyplot as plt


class PIDController:
    """PID 控制器类"""

    def __init__(self, Kp, Ki, Kd, setpoint=0.0):
        self.Kp = Kp          # 比例增益
        self.Ki = Ki          # 积分增益
        self.Kd = Kd          # 微分增益
        self.setpoint = setpoint  # 目标值
        self.last_error = 0.0     # 上一次误差
        self.integral = 0.0       # 误差积分累积值

    def update(self, measured_value, dt):
        """
        更新控制器
        :param measured_value: 当前测量值
        :param dt: 时间步长（秒）
        :return: 控制量
        """
        # 计算当前误差
        error = self.setpoint - measured_value
        # 比例环节
        P = self.Kp * error
        # 积分环节（限幅防止积分饱和）
        self.integral += error * dt
        self.integral = np.clip(self.integral, -10.0, 10.0)
        I = self.Ki * self.integral
        # 微分环节
        derivative = (error - self.last_error) / dt
        D = self.Kd * derivative
        # 总控制量
        output = P + I + D
        self.last_error = error
        return output


if __name__ == '__main__':
    # 设定 PID 参数
    Kp, Ki, Kd = 2.0, 0.5, 0.1
    target_speed = 20.0  # 目标速度 20 m/s（72 km/h）
    pid = PIDController(Kp, Ki, Kd, setpoint=target_speed)
    # 模拟车辆纵向动力学（简化一阶惯性 + 空气阻力）
    v = 0.0
    m = 1500.0     # 质量 kg
    Cd = 0.3       # 空气阻力系数
    Crr = 0.015    # 滚动阻力
    dt = 0.1
    total_time = 30.0
    times = np.arange(0, total_time, dt)
    v_history, u_history = [], []
    # 逐时间步模拟
    for t in times:
        u = pid.update(v, dt)
        drag = 0.5 * 1.225 * Cd * (2.0 * v**2) + Crr * m * 9.81
        accel = u / m - drag / m
        v = max(v + accel * dt, 0)
        v_history.append(v)
        u_history.append(u)
    # 可视化
    fig, axes = plt.subplots(2, 1, figsize=(8, 7))
    axes[0].plot(times, v_history, 'b-', linewidth=2, label='实际速度')
    axes[0].axhline(target_speed, color='r', linestyle='--', label=f'目标速度 {target_speed} m/s')
    axes[0].set_ylabel('速度 / m/s')
    axes[0].set_title(f'PID 速度控制响应（Kp={Kp}, Ki={Ki}, Kd={Kd}）')
    axes[0].legend()
    axes[0].grid(True)
    axes[1].plot(times, u_history, 'g-', linewidth=2)
    axes[1].set_ylabel('控制量 u（油门/刹车）')
    axes[1].set_xlabel('时间 / s')
    axes[1].set_title('PID 输出')
    axes[1].grid(True)
    plt.tight_layout()
    plt.savefig('pid_response.png', dpi=150)
    plt.show()
    # 输出关键指标
    v_ss = np.mean(v_history[-50:])
    overshoot = max(v_history) - target_speed
    print(f'稳态速度 = {v_ss:.2f} m/s')
    print(f'超调量 = {overshoot:.2f} m/s')
