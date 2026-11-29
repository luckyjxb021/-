# PID 纵向/横向控制

> 活页编号：RW-05-04
> 所属模块：模块五 预测·规划·控制
> 建议课时：2 学时
> 难度等级：★★
> 前置任务：RW-05-03 轨迹规划与平滑（获得参考轨迹）

---

## 【情境导入】

轨迹规划给你一条"应该怎么走"的线，但车辆实际速度总是不等于目标速度——要么偏快要么偏慢。PID 控制就是那个"自动踩油门/刹车、打方向"的控制器，让车辆的实际值跟踪上目标值。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解 PID 三环节（比例/积分/微分） |
| 技能 | 能实现 PID 控制器并调参 |
| 素养 | 建立"控制环=感知→决策→执行→再感知"的闭环思维 |

---

## 【知识准备】

**PID 公式**

```
u(t) = Kp · e(t) + Ki · ∫e(τ)dτ + Kd · de(t)/dt
```

| 环节 | 符号 | 作用 | 调大效果 |
|---|---|---|---|
| 比例 | Kp | 立即响应误差 | 反应快但可能超调/振荡 |
| 积分 | Ki | 消除稳态误差 | 消除余差但可能积分饱和 |
| 微分 | Kd | 预测趋势、抑制超调 | 减少振荡但放大噪声 |

**应用场景**
- 纵向控制：跟踪目标速度（油门/刹车）
- 横向控制：跟踪目标航向角（方向盘转角）

---

## 【任务实施】

### 步骤 1｜实现 PID 控制器

```python
#!/usr/bin/env python3
# 导入数值计算库
import numpy as np
# 导入绘图库
import matplotlib.pyplot as plt

# 定义 PID 控制器类
class PIDController:
    # 构造函数：传入三个增益系数
    def __init__(self, Kp, Ki, Kd, setpoint=0.0):
        # 比例增益
        self.Kp = Kp
        # 积分增益
        self.Ki = Ki
        # 微分增益
        self.Kd = Kd
        # 目标值（设定点）
        self.setpoint = setpoint
        # 上一次的误差（用于微分）
        self.last_error = 0.0
        # 误差积分累积值
        self.integral = 0.0

    # 更新函数：输入当前测量值，输出控制量
    def update(self, measured_value, dt):
        # 计算当前误差 = 目标值 - 测量值
        error = self.setpoint - measured_value
        # 比例环节：当前误差 × Kp
        P = self.Kp * error
        # 积分环节：误差累积 × Ki
        self.integral += error * dt
        # 积分限幅（防止积分饱和）
        self.integral = np.clip(self.integral, -10.0, 10.0)
        I = self.Ki * self.integral
        # 微分环节：误差变化率 × Kd
        derivative = (error - self.last_error) / dt
        D = self.Kd * derivative
        # 总控制量
        output = P + I + D
        # 保存本次误差供下次使用
        self.last_error = error
        # 返回控制量
        return output

# 主程序
if __name__ == '__main__':
    # ---- 设定 PID 参数 ----
    Kp, Ki, Kd = 2.0, 0.5, 0.1
    # 目标速度 20 m/s（72 km/h）
    target_speed = 20.0
    # 创建 PID 控制器
    pid = PIDController(Kp, Ki, Kd, setpoint=target_speed)

    # ---- 模拟车辆纵向动力学（简化：一阶惯性 + 空气阻力）----
    # 当前速度
    v = 0.0
    # 车辆质量（kg）
    m = 1500.0
    # 空气阻力系数
    Cd = 0.3
    # 滚动阻力
    Crr = 0.015
    # 模拟时间步长（秒）
    dt = 0.1
    # 总模拟时间（秒）
    total_time = 30.0
    # 时间序列
    times = np.arange(0, total_time, dt)
    # 存储速度历史
    v_history = []
    # 存储控制量（油门/刹车）历史
    u_history = []

    # 逐时间步模拟
    for t in times:
        # PID 输出控制量
        u = pid.update(v, dt)
        # 计算阻力（与速度平方成正比）
        drag = 0.5 * 1.225 * Cd * (2.0 * v**2) + Crr * m * 9.81
        # 加速度 = 控制力 / 质量 - 阻力 / 质量
        accel = u / m - drag / m
        # 更新速度（欧拉积分）
        v = max(v + accel * dt, 0)  # 速度不能为负
        # 记录历史
        v_history.append(v)
        u_history.append(u)

    # ---- 可视化 ----
    fig, axes = plt.subplots(2, 1, figsize=(8, 7))
    # 子图 1：速度响应
    axes[0].plot(times, v_history, 'b-', linewidth=2, label='实际速度')
    axes[0].axhline(target_speed, color='r', linestyle='--', label=f'目标速度 {target_speed} m/s')
    axes[0].set_ylabel('速度 / m/s')
    axes[0].set_title(f'PID 速度控制响应（Kp={Kp}, Ki={Ki}, Kd={Kd}）')
    axes[0].legend()
    axes[0].grid(True)
    # 子图 2：控制量
    axes[1].plot(times, u_history, 'g-', linewidth=2)
    axes[1].set_ylabel('控制量 u（油门/刹车）')
    axes[1].set_xlabel('时间 / s')
    axes[1].set_title('PID 输出')
    axes[1].grid(True)
    plt.tight_layout()
    plt.savefig('pid_response.png', dpi=150)
    plt.show()

    # 输出关键指标
    v_ss = np.mean(v_history[-50:])  # 最后 5 秒的平均速度（稳态）
    overshoot = max(v_history) - target_speed
    print(f'稳态速度 = {v_ss:.2f} m/s')
    print(f'超调量 = {overshoot:.2f} m/s')
    print(f'上升时间（10%→90%）≈ {np.argmax(np.array(v_history) > 0.9*target_speed) * dt:.1f} s')
```

### 步骤 2｜调参实验（Ziegler-Nichols 简化版）

| 参数组 | Kp | Ki | Kd | 效果 |
|---|---|---|---|---|
| A | 1.0 | 0.1 | 0.0 | 响应慢，有余差 |
| B（推荐） | 2.0 | 0.5 | 0.1 | 较快且稳定 |
| C | 5.0 | 0.0 | 0.0 | 快但超调大 |

### 步骤 3｜参数调优记录
- 调 Ki 消除余差
- 调 Kd 抑制超调
- 控制量限幅（油门最大、刹车最大）

---

## 【成果提交】

1. `pid_response.png`（速度响应 + 控制量图）
2. 调参记录表（至少 3 组 Kp/Ki/Kd + 效果对比）
3. 关键指标（稳态误差、超调量、上升时间）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 代码可运行 | 30% | | | |
| 调参有效 | 25% | | | |
| 指标计算 | 20% | | | |
| 调参记录 | 15% | | | |
| 报告规范 | 10% | | | |

---

## 【拓展提升】

- **衔接**：PID 输出 → RW-06-02 LKA 横向控制 / RW-06-03 AEB 制动控制
- **岗课赛证**：规控算法岗

---

## 【反思改进】

记录：为什么纯 PID 在高频噪声环境下需要加低通滤波？微分环节为什么放大噪声？
