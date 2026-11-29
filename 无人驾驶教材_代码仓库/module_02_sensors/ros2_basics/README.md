# RW-02-00 ROS2 基础：节点、话题、TF、launch

> 对应活页任务：RW-02-00
> 建议课时：4 学时 | 难度：★★★

## 功能

一个完整的 ROS2 功能包 `my_perception`，演示：
- **发布者/订阅者**：`camera_node` 发布图像，`detector_node` 订阅并输出检测框
- **TF 广播**：`tf_node` 发布 `base_link → camera_link` 变换
- **launch**：一键启动三个节点

## 目录结构

```
ros2_basics/
├── package.xml
├── setup.py
├── src/
│   ├── camera_node.py      # 相机发布节点
│   ├── detector_node.py    # 检测订阅节点
│   └── tf_node.py          # TF 广播节点
└── launch/
    └── perception.launch.py  # 一键启动
```

## 环境

```bash
source /opt/ros/humble/setup.bash
```

## 编译与运行

```bash
# 1. 把本目录复制到 ROS2 工作区
cp -r ros2_basics ~/ros2_ws/src/my_perception
# 2. 编译
cd ~/ros2_ws && colcon build --packages-select my_perception
# 3. 加载环境
source install/setup.bash
# 4. 一键启动
ros2 launch my_perception perception.launch.py
# 5. 另开终端查看话题（需 new 终端里 source 环境）
ros2 topic echo /detector/boxes
ros2 run tf2_ros tf2_echo base_link camera_link
```

## 输出

- 终端打印图像帧、检测框信息
- `tf2_echo` 输出相机相对车辆的位姿

## 对应活页

详见 `活页手册/模块二/RW-02-00_ROS2基础_节点话题TF启动.md`。