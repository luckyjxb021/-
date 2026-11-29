# 纯跟踪（Pure Pursuit）与 MPC 入门

> 活页编号：RW-05-05
> 所属模块：模块五 预测·规划·控制
> 建议课时：3 学时
> 难度等级：★★★
> 前置任务：RW-05-04 PID 控制

---

## 【情境导入】

车辆在弯道上行驶——如果方向盘打晚了就会压线。纯跟踪（Pure Pursuit）是一个"看着前方目标点、提前打方向"的简单而有效的横向控制算法。本任务实现它，并理解 MPC 的优化思路。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解纯跟踪原理（预瞄点、前轮转角公式）；了解 MPC 基本概念 |
| 技能 | 能实现纯跟踪控制器；理解 MPC 的代价函数优化思想 |
| 素养 | 理解"预瞄驾驶"的仿生思路 |

---

## 【知识准备】

**纯跟踪原理**
- 车辆有一个"预瞄距离"（look-ahead distance），在参考轨迹前方找预瞄点
- 根据预瞄点与车辆的几何关系，计算前轮转角 δ
- 公式：`δ = atan(2 · L · sin(α) / ld)` 其中 L=轴距，α=预瞄角，ld=预瞄距离

**MPC（模型预测控制）概念**
- 用车辆运动学模型预测未来 N 步（预测时域）
- 优化控制量 u 使轨迹误差最小
- 每一步只执行第一步控制量，然后滚动优化
- 代价函数：`J = Σ(位置误差 + 速度误差 + 控制量惩罚)`

---

## 【任务实施】

### 步骤 1｜实现纯跟踪控制器

```python
#!/usr/bin/env python3
# 导入数值计算库
import numpy as np
# 导入绘图库
import matplotlib.pyplot as plt

# 定义纯跟踪控制器
class PurePursuitController:
    def __init__(self, wheelbase=2.5, lookahead_gain=0.5):
        # 车辆轴距（米）：前轮到后轴的距离
        self.wheelbase = wheelbase
        # 预瞄距离增益（用于动态调整预瞄距离）
        self.lookahead_gain = lookahead_gain

    # 计算控制量：前轮转角 δ
    def compute_steering(self, cx, cy, yaw, v):
        # 动态预瞄距离：速度越快、看越远（最小 5m、最大 30m）
        ld = np.clip(self.lookahead_gain * v, 5.0, 30.0)
        # 在参考轨迹上找最近预瞄点
        # 简化：假设参考轨迹是路径点列表 cx, cy
        idx = int(ld / 2.0)  # 简化：按距离找预瞄点索引
        idx = min(idx, len(cx) - 1)
        # 预瞄点坐标
        tx, ty = cx[idx], cy[idx]
        # 车辆到预瞄点的相对坐标
        dx = tx - cx[0]  # 简化：假设车辆在路径起点
        dy = ty - cy[0]
        # 预瞄角 α
        alpha = np.arctan2(dy, dx) - yaw
        # 纯跟踪公式：δ = atan(2·L·sin(α) / ld)
        delta = np.arctan(2.0 * self.wheelbase * np.sin(alpha) / ld)
        # 返回转角（弧度）和预瞄距离（方便可视化）
        return delta, ld

# 主程序
if __name__ == '__main__':
    # 创建一个 S 弯参考轨迹
    s = np.linspace(0, 4 * np.pi, 200)
    # x 匀速前进，y 做正弦弯道
    cx = s * 10.0
    cy = 30 * np.sin(s * 0.5)
    # 航向角（切线方向）
    yaw = np.arctan2(np.diff(cy), np.diff(cx))
    # 速度（恒定 15 m/s = 54 km/h）
    v = 15.0
    # 创建纯跟踪控制器
    pp = PurePursuitController(wheelbase=2.5, lookahead_gain=0.5)
    # 模拟车辆沿轨迹行驶
    steer_history = []
    ld_history = []
    x_sim, y_sim = [cx[0]], [cy[0]]
    # 车辆初始位置在轨迹起点
    for i in range(len(cx) - 1):
        delta, ld = pp.compute_steering(cx, cy, yaw[i], v)
        steer_history.append(delta)
        ld_history.append(ld)
        # 简化车辆运动模型（自行车模型）
        x_sim.append(x_sim[-1] + v * np.cos(yaw[i]) * 0.1)
        y_sim.append(y_sim[-1] + v * np.sin(yaw[i]) * 0.1)

    # ---- 可视化 ----
    fig, axes = plt.subplots(2, 1, figsize=(8, 8))
    # 子图 1：轨迹跟踪效果
    axes[0].plot(cx, cy, 'k--', linewidth=1, label='参考轨迹')
    axes[0].plot(x_sim, y_sim, 'b-', linewidth=2, label='实际轨迹')
    axes[0].scatter([cx[0]], [cy[0]], c='green', s=100, marker='*', label='起点')
    axes[0].set_xlabel('x / m')
    axes[0].set_ylabel('y / m')
    axes[0].set_title('纯跟踪轨迹跟踪效果')
    axes[0].legend()
    axes[0].axis('equal')
    axes[0].grid(True)
    # 子图 2：前轮转角
    axes[1].plot(steer_history, 'r-', linewidth=2)
    axes[1].set_xlabel('时间步')
    axes[1].set_ylabel('转角 δ / rad')
    axes[1].set_title('前轮转角变化')
    axes[1].grid(True)
    plt.tight_layout()
    plt.savefig('pure_pursuit.png', dpi=150)
    plt.show()
```

### 步骤 2｜理解 MPC 代价函数

```
J = Σ [ 跟踪误差² + 控制量² + 控制变化率² ]
```

| 项 | 权重 Q/R | 作用 |
|---|---|---|
| 位置跟踪误差 | Q_x, Q_y | 让车靠近参考轨迹 |
| 航向误差 | Q_yaw | 让车头对准行驶方向 |
| 控制量（转角/油门） | R |  penalize 大操作（舒适） |
| 控制变化率 | R_delta |  penalize 急打方向（平滑） |

MPC 求解：在每个控制周期，求解上述最优化问题，得到当前最优控制量 u*，只执行第一步，下一时刻重新优化。

### 步骤 3｜对比：纯跟踪 vs MPC

| 维度 | 纯跟踪 | MPC |
|---|---|---|
| 复杂度 | 低（解析公式） | 高（求解优化问题） |
| 约束处理 | 弱 | 强（可加转角限幅、速度限制） |
| 预测能力 | 无（只看预瞄点） | 有（预测未来 N 步） |
| 适用场景 | 结构化道路 | 复杂动态环境 |

---

## 【成果提交】

1. `pure_pursuit.png`（轨迹跟踪效果 + 转角图）
2. 调参记录（预瞄距离增益 vs 跟踪误差）
3. 100 字说明：纯跟踪 vs MPC 的核心区别

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 纯跟踪代码可运行 | 30% | | | |
| 跟踪效果（误差小） | 25% | | | |
| 转角变化合理 | 20% | | | |
| MPC 概念理解 | 15% | | | |
| 对比说明 | 10% | | | |

---

## 【拓展提升】

- **衔接**：纯跟踪输出 → RW-06-02 LKA 横向控制
- **岗课赛证**：规控算法岗
- **进阶**：完整实现 MPC（用 cvxpy 求解二次规划）

---

## 【反思改进】

记录：纯跟踪的"预瞄距离"随速度变大有什么好处和风险？
