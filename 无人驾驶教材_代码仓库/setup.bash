#!/bin/bash
# 无人驾驶教材配套代码 · 一键安装脚本
# 使用方法：bash setup.bash
# 适用系统：Ubuntu 22.04 + ROS2 Humble

set -e  # 遇到错误立即退出

echo "===== 无人驾驶教材代码仓库 · 环境安装 ====="

# ---- 检查 Ubuntu 版本 ----
if [ -f /etc/os-release ]; then
    . /etc/os-release
    if [ "$ID" != "ubuntu" ] || [ "${VERSION_ID}" != "22.04" ]; then
        echo "警告：推荐 Ubuntu 22.04，当前版本 $NAME $VERSION"
    fi
fi

# ---- 检查 ROS2 Humble ----
if ! dpkg -s ros-humble-desktop &> /dev/null; then
    echo "未检测到 ROS2 Humble，开始安装..."
    sudo apt update && sudo apt install -y \
        ros-humble-desktop \
        ros-humble-tf2-ros \
        ros-humble-sensor-msgs-py
else
    echo "ROS2 Humble 已安装"
fi

# ---- 检查 Python 版本 ----
PYTHON_VER=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $PYTHON_VER"

# ---- 安装 Python 依赖 ----
echo "安装 Python 依赖..."
pip3 install -r requirements.txt --user

# ---- 创建 ROS2 工作区（如果不存在）----
if [ ! -d "$HOME/ros2_ws/src/my_perception" ]; then
    echo "创建 ROS2 功能包 my_perception..."
    source /opt/ros/humble/setup.bash
    cd $HOME/ros2_ws/src 2>/dev/null || (mkdir -p $HOME/ros2_ws/src && cd $HOME/ros2_ws/src)
    ros2 pkg create --build-type ament_python --dependencies rclpy my_perception
else
    echo "ROS2 功能包 my_perception 已存在"
fi

echo "===== 安装完成 ====="
echo "使用前请先运行：source /opt/ros/humble/setup.bash"
