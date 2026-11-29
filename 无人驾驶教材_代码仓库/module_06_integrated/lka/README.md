# RW-06-02 车道保持辅助（LKA）

> 对应活页任务：RW-06-02
> 建议课时：4 学时 | 难度：★★★★

## 功能

CARLA 中实现 LKA 闭环：相机图像 → 车道检测 → CTE 计算 → PID → 转向控制 → 保持车道。

## 前置

1. 启动 CARLA Server：
   ```bash
   cd ~/carla/CARLA_0.9.15 && ./CarlaUE4.sh -quality-level=Low
   ```
2. 启动 carla-ros-bridge（发布相机话题）：
   ```bash
   ros2 launch carla_ros_bridge carla_ros_bridge.launch.py town:=Town03
   ```

## 依赖

```bash
pip install carla rclpy opencv-python numpy
source /opt/ros/humble/setup.bash
```

## 运行

```bash
python3 lka_node.py
```

## 闭环结构

```
CARLA 相机 → /carla/ego_vehicle/rgb_front/image → 车道检测 → CTE
          → PID → 转向角 → vehicle.apply_control()
```

## 输出

- 终端每 20 步打印 CTE 与转角
- 车辆在 CARLA 中保持车道行驶

**合格标准**：车辆横向偏差 ≤ 0.3m。

## 对应活页

详见 `活页手册/模块六/RW-06-02_车道保持辅助LKA.md`。