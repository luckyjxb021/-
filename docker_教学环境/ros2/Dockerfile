# ROS2 Humble 教学环境 Dockerfile
# 适用于模块二~模块五（感知/定位/规划控制）
# 所有机器可运行（含 Intel/AMD 核显）

FROM osrf/ros:humble-desktop-full

# 避免交互式安装提示
ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8

# ---- 安装 ROS2 教学包 ----
RUN apt-get update && apt-get install -y --no-install-recommends \
    # 传感器与消息
    ros-humble-sensor-msgs-py \
    ros-humble-tf2-ros \
    ros-humble-tf2-tools \
    # 可视化与工具
    ros-humble-rviz2 \
    ros-humble-rqt \
    # Python 工具
    python3-pip \
    python3-colcon-common-extensions \
    python3-rosdep \
    git \
    wget \
    curl \
    vim \
    && rm -rf /var/lib/apt/lists/*

# ---- 安装 Python 依赖（感知/规划/控制）----
RUN pip3 install --no-cache-dir \
    opencv-python \
    numpy \
    matplotlib \
    open3d \
    ultralytics \
    scikit-learn \
    seaborn \
    scipy

# ---- 设置工作区 ----
RUN mkdir -p /root/ros2_ws/src
WORKDIR /root/ros2_ws

# ---- 设置 ROS2 环境（每次启动自动 source）----
RUN echo "source /opt/ros/humble/setup.bash" >> /root/.bashrc
RUN echo "source /root/ros2_ws/install/setup.bash" >> /root/.bashrc

# ---- 暴露常见端口（可选）----
EXPOSE 2000 2001

# ---- 默认启动 bash ----
CMD ["bash"]
