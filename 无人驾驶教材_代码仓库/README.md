# 无人驾驶人工智能技术 · 活页式教材配套代码仓库

> 面向对象：职业本科（应用型本科）
> 总任务：26 核心（64 学时）+ 6 拓展（选做）
> 平台：CARLA 0.9.15 + ROS2 Humble + Ubuntu 22.04 + Python 3.10
> 代码风格：**中文逐行注释**（适配教学）

---

## 仓库结构

| 目录 | 对应模块 | 内容 |
|---|---|---|
| `module_01_cognition/` | 模块一 认知法规 | 无代码，偏认知 |
| `module_02_sensors/` | 模块二 传感器+ROS2 | ROS2 节点、标定、GNSS 解析 |
| `module_03_perception/` | 模块三 环境感知 | OpenCV、YOLO、车道线、点云、评估 |
| `module_04_localization/` | 模块四 定位建图 | 坐标变换、RTK、SLAM |
| `module_05_planning_control/` | 模块五 预测规划控制 | FSM、A*、轨迹、PID、纯跟踪 |
| `module_06_integrated/` | 模块六 CARLA+ROS2 | LKA、AEB、场景库 SIL |
| `utils/` | 通用工具 | 可视化、数据辅助 |

每个子目录包含：`README.md`（任务说明）+ 代码文件（`.py`）。

---

## 环境配置

### 最低要求

| 项目 | 配置 |
|---|---|
| OS | Ubuntu 22.04 LTS |
| CPU | 4 核+ |
| 内存 | 8 GB+（建议 16 GB） |
| Python | 3.10 |
| ROS2 | Humble Hawksbill |

### 快速安装

```bash
# 1. 克隆仓库
cd ~
git clone <仓库地址>
cd 无人驾驶教材_代码仓库

# 2. 一键安装依赖
bash setup.bash

# 3. 激活 ROS2 环境
source /opt/ros/humble/setup.bash
```

### 手动安装依赖

```bash
# ROS2 Humble
sudo apt update && sudo apt install -y \
    ros-humble-desktop \
    ros-humble-carla-ros-bridge \
    ros-humble-tf2-ros \
    ros-humble-sensor-msgs-py

# Python 依赖
pip install -r requirements.txt
```

---

## 任务对应关系

| 代码文件 | 对应活页任务 | 难度 |
|---|---|---|
| `module_02_sensors/ros2_basics/src/*.py` | RW-02-00 | ★★★ |
| `module_02_sensors/camera_calibration/calibrate_camera.py` | RW-02-02 | ★★ |
| `module_02_sensors/gnss_rtk_imu/nmea_parser.py` | RW-02-05 | ★★ |
| `module_03_perception/opencv_preprocess/preprocess_pipeline.py` | RW-03-01 | ★★ |
| `module_03_perception/yolo_detection/yolo_detect.py` | RW-03-02 | ★★★ |
| `module_03_perception/lane_detection/lane_detect.py` | RW-03-03 | ★★ |
| `module_03_perception/pointcloud_clustering/pointcloud_cluster.py` | RW-03-04 | ★★★ |
| `module_03_perception/perception_eval/metrics_calc.py` | RW-03-05 | ★★ |
| `module_04_localization/coordinate_transform/tf_transform.py` | RW-04-01 | ★★ |
| `module_04_localization/rtk_trajectory/rtk_visualization.py` | RW-04-02 | ★★ |
| `module_04_localization/slam_lidar/icp_registration.py` | RW-04-03 | ★★★ |
| `module_05_planning_control/fsm_decision/fsm_decision_node.py` | RW-05-01 | ★★ |
| `module_05_planning_control/astar_planning/astar.py` | RW-05-02 | ★★★ |
| `module_05_planning_control/trajectory_smooth/quintic_poly.py` | RW-05-03 | ★★★ |
| `module_05_planning_control/pid_control/pid_controller.py` | RW-05-04 | ★★ |
| `module_05_planning_control/pure_pursuit/pure_pursuit.py` | RW-05-05 | ★★★ |
| `module_06_integrated/lka/lka_node.py` | RW-06-02 | ★★★★ |
| `module_06_integrated/aeb/aeb_controller.py` | RW-06-03 | ★★★★ |
| `module_06_integrated/scenario_test/scenario_library.py` | RW-06-04 | ★★★ |

---

## 注意事项

1. **模拟数据优先**：所有代码均支持"模拟数据模式"，无需真实硬件即可运行
2. **CARLA 需单独下载**：从 [carla.org](https://carla.org/) 下载，不在仓库内
3. **ROS2 功能包**：`module_02_sensors/ros2_basics/` 是一个完整 ROS2 功能包，需 `colcon build` 编译
4. **代码提取**：代码已从活页手册中提取并整理，每行中文注释保留

---

## 许可

教材配套代码，仅供教学使用。
