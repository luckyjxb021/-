# 自动紧急制动（AEB）

> 活页编号：RW-06-03
> 所属模块：模块六 综合项目（CARLA + ROS2）
> 建议课时：4 学时
> 难度等级：★★★★
> 前置任务：RW-02-04 传感器认知、RW-05-04 PID 控制、RW-06-01 CARLA 环境搭建

---

## 【情境导入】

前方突然出现行人或前车急刹，人类反应不过来——AEB（自动紧急制动）就是车辆的最后一道防线：感知障碍 → 计算碰撞时间 → 来不及就自动刹停。本任务在 CARLA 中实现 AEB。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解 TTC（碰撞时间）模型；知道 AEB 分级预警策略 |
| 技能 | 能在 CARLA 中检测前方障碍物距离；能实现 TTC 制动触发 |
| 素养 | 理解"安全冗余"设计——最后一层防线 |

---

## 【知识准备】

**TTC（Time To Collision）碰撞时间**

```
TTC = 相对距离 / 相对速度
```

- TTC < 1.5s → 预警
- TTC < 0.8s → 紧急制动
- 相对距离 = 前车距离 - 本车速度 × 反应时间

**AEB 分级预警**

| 等级 | TTC 阈值 | 响应 |
|---|---|---|
| 预警（提示音+仪表盘闪烁） | TTC < 2.0s | 提醒驾驶员 |
| 预制动（部分刹车） | TTC < 1.5s | 自动施加 30% 制动力 |
| 紧急制动 | TTC < 0.8s | 自动全制动 |

---

## 【任务实施】

### 步骤 1｜CARLA AEB 完整实现

```python
#!/usr/bin/env python3
# 导入 CARLA API
import carla
# 导入 numpy
import numpy as np
# 导入 time
import time
# 导入 math
import math

# 定义 AEB 控制器
class AEBController:
    def __init__(self):
        # AEB 阈值（秒）
        self.ttc_warning = 2.0    # 预警阈值
        self.ttc_pre_brake = 1.5  # 预制动阈值
        self.ttc_emergency = 0.8  # 紧急制动阈值
        # 驾驶员反应时间（秒）
        self.reaction_time = 0.5

    # 计算制动强度：0=不刹，1=全刹
    def compute_brake(self, distance, ego_speed, lead_speed):
        # 相对速度（本车比前车快多少）
        rel_speed = max(ego_speed - lead_speed, 0.1)  # 避免除零
        # 碰撞时间
        ttc = distance / rel_speed
        # 分级响应
        if ttc < self.ttc_emergency:
            brake_level = 1.0      # 紧急制动
            level_str = 'EMERGENCY'
        elif ttc < self.ttc_pre_brake:
            brake_level = 0.5      # 预制动
            level_str = 'PRE_BRAKE'
        elif ttc < self.ttc_warning:
            brake_level = 0.0      # 仅预警，不刹车
            level_str = 'WARNING'
        else:
            brake_level = 0.0
            level_str = 'SAFE'
        return brake_level, ttc, level_str

# 主程序
if __name__ == '__main__':
    # ---- 1. 连接 CARLA ----
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    bp_lib = world.get_blueprint_library()

    # ---- 2. 生成自车（ego vehicle）----
    vehicle_bp = bp_lib.find('vehicle.tesla.model3')
    spawn_points = world.get_map().get_spawn_points()
    ego_spawn = spawn_points[0]
    ego_vehicle = world.spawn_actor(vehicle_bp, ego_spawn)

    # ---- 3. 生成前车（lead vehicle），放在自车前方 30 米 ----
    lead_bp = bp_lib.find('vehicle.audi.tt')
    # 获取自车前方 30 米的位置
    ego_transform = ego_vehicle.get_transform()
    ego_location = ego_transform.location
    ego_rotation = ego_transform.rotation
    # 前车放在自车正前方 30m
    lead_location = carla.Location(
        x=ego_location.x + 30.0 * math.cos(math.radians(ego_rotation.yaw)),
        y=ego_location.y + 30.0 * math.sin(math.radians(ego_rotation.yaw)),
        z=ego_location.z
    )
    lead_spawn = carla.Transform(lead_location, ego_rotation)
    lead_vehicle = world.spawn_actor(lead_bp, lead_spawn)
    print(f'自车已生成，前方 {30.0} 米有前车')

    # ---- 4. 添加激光雷达用于测距 ----
    lidar_bp = bp_lib.find('sensor.lidar.ray_cast')
    lidar_bp.set_attribute('range', '100')
    lidar_bp.set_attribute('rotation_frequency', '10')
    lidar_bp.set_attribute('channels', '64')
    lidar_transform = carla.Transform(carla.Location(x=0.0, z=2.0))
    lidar = world.spawn_actor(lidar_bp, lidar_transform, attach_to=ego_vehicle)

    # ---- 5. 让前车匀速行驶，自车也匀速行驶（模拟追尾场景）----
    traffic_manager = client.get_trafficmanager()
    # 前车：慢速 20 km/h
    lead_vehicle.set_autopilot(True, traffic_manager.get_port())
    traffic_manager.set_vehicle_speed(lead_vehicle, 20.0)
    # 自车：快速 50 km/h（会产生追尾风险）
    ego_vehicle.set_autopilot(True, traffic_manager.get_port())
    traffic_manager.set_vehicle_speed(ego_vehicle, 50.0)

    # ---- 6. AEB 主循环 ----
    aeb = AEBController()
    ttc_history = []
    brake_history = []
    distance_history = []
    dt = 0.05
    print('AEB 开始运行，观察 TTC 与制动响应...')
    try:
        for step in range(400):
            # 获取两车距离
            ego_loc = ego_vehicle.get_location()
            lead_loc = lead_vehicle.get_location()
            distance = ego_loc.distance(lead_loc)
            # 获取自车速度（km/h → m/s）
            ego_speed = ego_vehicle.get_velocity().length()  # m/s
            lead_speed = lead_vehicle.get_velocity().length()
            # 计算制动
            brake, ttc, level = aeb.compute_brake(distance, ego_speed, lead_speed)
            # 应用制动
            ego_vehicle.apply_control(carla.VehicleControl(
                throttle=0.0,
                steer=0.0,
                brake=float(brake)
            ))
            # 记录
            ttc_history.append(ttc)
            brake_history.append(brake)
            distance_history.append(distance)
            # 打印状态
            if step % 20 == 0:
                print(f'距离={distance:.1f}m, TTC={ttc:.2f}s, '
                      f'制动={level}, 制动强度={brake:.1f}')
            time.sleep(dt)
    except KeyboardInterrupt:
        print('用户中断')
    finally:
        # ---- 7. 绘制 TTC 曲线 ----
        import matplotlib.pyplot as plt
        t_vals = np.arange(len(ttc_history)) * dt
        fig, axes = plt.subplots(3, 1, figsize=(10, 10))
        axes[0].plot(t_vals, ttc_history, 'b-', linewidth=2, label='TTC')
        axes[0].axhline(0.8, color='r', linestyle='--', label='紧急制动阈值')
        axes[0].axhline(1.5, color='orange', linestyle='--', label='预制动阈值')
        axes[0].axhline(2.0, color='g', linestyle='--', label='预警阈值')
        axes[0].set_ylabel('TTC / s')
        axes[0].set_title('AEB 碰撞时间 TTC 曲线')
        axes[0].legend()
        axes[0].grid(True)
        axes[1].plot(t_vals, distance_history, 'k-', linewidth=2)
        axes[1].set_ylabel('距离 / m')
        axes[1].set_title('自车与前车距离')
        axes[1].grid(True)
        axes[2].plot(t_vals, brake_history, 'r-', linewidth=2)
        axes[2].set_ylabel('制动强度')
        axes[2].set_xlabel('时间 / s')
        axes[2].set_title('制动强度响应')
        axes[2].grid(True)
        plt.tight_layout()
        plt.savefig('aeb_result.png', dpi=150)
        plt.show()
        # 清理
        ego_vehicle.destroy()
        lead_vehicle.destroy()
        lidar.destroy()
        print('AEB 结束，已保存 aeb_result.png')
```

### 步骤 2｜安全测试
- 确保前车在自车前方至少 30m 开始实验
- 逐步降低 AEB 阈值，观察是否误触发（TTC > 2s 触发为误触发）
- 检查制动响应时间（从 TTC < 阈值到制动 ≤ 0.1s）

### 步骤 3｜结果分析
- TTC 曲线是否在制动时陡降？
- 制动是否能在碰撞前停住（最终距离 > 0）？

---

## 【成果提交】

1. `aeb_result.png`（TTC 曲线 + 距离曲线 + 制动曲线）
2. CARLA 录屏（追尾/制动过程）
3. 误触发/漏触发分析（100 字）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 代码可运行 | 25% | | | |
| TTC 计算正确 | 25% | | | |
| 分级制动逻辑 | 20% | | | |
| 录屏与图表 | 20% | | | |
| 安全分析 | 10% | | | |

---

## 【拓展提升】

- **衔接**：AEB → RW-06-05 场景库与 SIL 测试
- **岗课赛证**：功能安全、技能大赛"自动驾驶场景应用"
- **进阶**：加入毫米波雷达（CARLA 内置）做 TTC 计算，对比激光雷达精度

---

## 【反思改进】

记录：为什么 TTC 模型不考虑前车刹车灯信号？如何加入多传感器融合提升 AEB 可靠性？
