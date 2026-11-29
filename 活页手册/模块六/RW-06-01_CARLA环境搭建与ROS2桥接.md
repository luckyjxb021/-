# CARLA 环境搭建与 carla-ros-bridge

> 活页编号：RW-06-01
> 所属模块：模块六 综合项目（CARLA + ROS2）
> 建议课时：2 学时
> 难度等级：★★★
> 前置任务：RW-02-00 ROS2 基础、RW-02-01 摄像头成像、RW-02-04 传感器认知

---

## 【情境导入】

你还没有一辆真车、一套真传感器，但你需要一个"虚拟试车场"：能模拟各种天气、道路、交通场景。CARLA（Car Learning to Act）就是这样一个开源 3D 仿真平台。本任务完成 CARLA 安装、启动一辆车、添加传感器，并通过 `carla-ros-bridge` 把数据发布到 ROS2 话题，在 rviz2 中可视化。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 了解 CARLA 架构（Server/Client）；理解 carla-ros-bridge 的数据流 |
| 技能 | 能启动 CARLA 并加载地图；能用 Python API 生成车辆与传感器；能配置 ros-bridge |
| 素养 | 理解"仿真在环"的工程范式 |

---

## 【知识准备】

**CARLA 架构**
- **CARLA Server**：仿真引擎（Unreal Engine），负责物理、渲染、传感器模拟
- **CARLA Client**：Python API，通过 TCP 连接 Server，控制车辆/传感器/天气
- **carla-ros-bridge**：连接 CARLA 与 ROS2 的桥梁，把 CARLA 传感器数据发布为 ROS2 话题

**数据流**

```
CARLA Server（仿真世界）
    ↓ 传感器数据
CARLA Client（Python API）
    ↓ carla-ros-bridge
ROS2 话题（/carla/ego_vehicle/...）
    ↓ 订阅
rviz2 可视化 / 你的算法节点
```

---

## 【任务实施】

### 步骤 1｜安装与启动 CARLA

```bash
# 安装 CARLA（以 0.9.15 为例）
cd ~
mkdir carla && cd carla
# 从 https://carla.org/ 下载 CARLA_0.9.15.tar.gz
tar -xzf CARLA_0.9.15.tar.gz
cd CARLA_0.9.15/PythonAPI/carla
# 安装 CARLA Python API
pip install -e .
# 安装依赖
pip install pygame numpy
```

### 步骤 2｜启动 CARLA Server

```bash
# 打开终端，进入 CARLA 目录
cd ~/carla/CARLA_0.9.15
# 启动 Server（自动打开 Unreal 窗口，渲染视角）
./CarlaUE4.sh -quality-level=Low
# 若窗口卡顿，用无头模式（不渲染，省 GPU）
./CarlaUE4.sh -quality-level=Low -windowed -ResX=800 -ResY=600
```

### 步骤 3｜Python API 基础：生成车辆与传感器

```python
#!/usr/bin/env python3
# 导入 CARLA Python API
import carla
# 导入 numpy
import numpy as np
# 导入 time（用于等待和同步）
import time
# 导入 math（用于角度转换）
import math

# 主程序
if __name__ == '__main__':
    # ---- 连接 CARLA Server ----
    client = carla.Client('localhost', 2000)       # 连接地址和端口
    client.set_timeout(10.0)                        # 连接超时 10 秒
    world = client.get_world()                      # 获取世界对象
    blueprint_library = world.get_blueprint_library()  # 蓝图库

    # ---- 生成自车（ego vehicle）----
    # 查找车辆蓝图：Tesla Model 3
    vehicle_bp = blueprint_library.find('vehicle.tesla.model3')
    # 选择生成点（Town03 的某个路口）
    spawn_point = world.get_map().get_spawn_points()[0]
    # 生成车辆
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)
    print(f'自车已生成，ID = {vehicle.id}')
    # 设置自动驾驶（CARLA 内置 Traffic Manager）
    vehicle.set_autopilot(True)

    # ---- 添加前视摄像头 ----
    camera_bp = blueprint_library.find('sensor.camera.rgb')
    camera_bp.set_attribute('image_size_x', '800')   # 宽度 800 像素
    camera_bp.set_attribute('image_size_y', '600')   # 高度 600 像素
    camera_bp.set_attribute('fov', '90')             # 视场角 90°
    # 把相机装在车头前方、上方 1.5 米
    camera_transform = carla.Transform(
        carla.Location(x=2.5, z=1.5),               # 前 2.5m、高 1.5m
        carla.Rotation(pitch=-10)                    # 俯仰角 -10°（略向下看）
    )
    # 生成相机并绑定到车辆
    camera = world.spawn_actor(camera_bp, camera_transform, attach_to=vehicle)
    print('摄像头已生成并绑定到自车')

    # ---- 添加激光雷达 ----
    lidar_bp = blueprint_library.find('sensor.lidar.ray_cast')
    lidar_bp.set_attribute('range', '100')            # 探测距离 100m
    lidar_bp.set_attribute('rotation_frequency', '10')  # 10Hz
    lidar_bp.set_attribute('channels', '64')          # 64 通道
    lidar_transform = carla.Transform(
        carla.Location(x=0.0, z=2.0)                 # 车顶
    )
    lidar = world.spawn_actor(lidar_bp, lidar_transform, attach_to=vehicle)
    print('激光雷达已生成')

    # ---- 监听传感器数据 ----
    def camera_callback(image):
        # image.convert(carla.ColorConverter.Raw) 转换格式
        # 这里仅打印尺寸，实际可保存图像
        pass

    def lidar_callback(point_cloud):
        # 点云数据（CARLA 内部格式）
        # 每帧约 10 万个点
        pass

    # 启动监听
    camera.listen(lambda img: print(f'相机帧: {img.frame}, 尺寸: {img.width}x{img.height}'))
    lidar.listen(lambda pc: print(f'点云帧: {pc.frame}, 点数: {len(pc.raw_data)//16}'))

    # ---- 让车辆行驶 10 秒 ----
    time.sleep(10.0)
    print('10 秒行驶结束')

    # ---- 清理 ----
    camera.stop()         # 停止监听
    lidar.stop()
    camera.destroy()      # 销毁传感器
    lidar.destroy()
    vehicle.destroy()     # 销毁车辆
    print('所有 Actor 已销毁')
```

### 步骤 4｜安装并配置 carla-ros-bridge

```bash
# 克隆 ROS2 版 carla-ros-bridge（社区维护版）
cd ~/ros2_ws/src
git clone https://github.com/carla-simulator/ros-bridge.git
# 安装依赖
cd ~/ros2_ws && rosdep install --from-paths src --ignore-src -r -y
# 编译
colcon build --packages-select carla_ros_bridge
source install/setup.bash
```

### 步骤 5｜启动 ros-bridge 并在 rviz2 中查看

```bash
# 终端 1：CARLA Server 保持运行
cd ~/carla/CARLA_0.9.15 && ./CarlaUE4.sh -quality-level=Low

# 终端 2：启动 carla-ros-bridge（需 CARLA Client 连接）
ros2 launch carla_ros_bridge carla_ros_bridge.launch.py \
    town:=Town03 \
    host:=localhost \
    port:=2000

# 终端 3：启动 rviz2
rviz2
```

在 rviz2 中：
1. 添加 `PointCloud2` 显示，话题选 `/carla/ego_vehicle/lidar`
2. 添加 `Image` 显示，话题选 `/carla/ego_vehicle/rgb_front`
3. 应能看到实时点云和相机图像

### 步骤 6｜验证数据流

```bash
# 检查 ROS2 话题列表
ros2 topic list | grep carla
# 预期输出包含：
# /carla/ego_vehicle/imu
# /carla/ego_vehicle/lidar
# /carla/ego_vehicle/rgb_front/image
# /carla/ego_vehicle/gnss

# 查看点云话题
ros2 topic echo /carla/ego_vehicle/lidar --once
```

---

## 【成果提交】

1. CARLA Server 截图（3D 场景 + 自车）
2. rviz2 截图（点云 + 相机图像同时在视野中）
3. `ros2 topic list` 输出截图
4. 100 字数据流说明

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| CARLA 成功启动 | 25% | | | |
| 车辆与传感器生成 | 20% | | | |
| ros-bridge 数据流通 | 25% | | | |
| rviz2 可视化成功 | 20% | | | |
| 说明文档 | 10% | | | |

---

## 【拓展提升】

- **衔接**：数据流通 → RW-06-02 LKA（订阅图像做车道检测）
- **岗课赛证**：仿真测试岗
- **进阶**：用 CARLA 场景编辑器自定义测试场景

---

## 【反思改进】

记录：CARLA 仿真和真车路测各有什么局限性？为什么仿真不能完全替代路测？
