# CARLA 0.9.15 教学环境 Dockerfile
# ⚠️ 需要 NVIDIA GPU（nvidia-docker）
# 用于模块六综合项目（LKA / AEB / 场景测试）

FROM nvidia/cuda:12.2.2-cudnn8-runtime-ubuntu22.04

# 避免交互式安装提示
ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8

# ---- 安装 ROS2 Humble ----
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg \
    lsb-release \
    && curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
        -o /usr/share/keyrings/ros-archive-keyring.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
        http://packages.ros.org/ros2/ubuntu jammy main" \
        > /etc/apt/sources.list.d/ros2.list \
    && apt-get update && apt-get install -y --no-install-recommends \
        ros-humble-desktop \
        ros-humble-tf2-ros \
        ros-humble-sensor-msgs-py \
        python3-colcon-common-extensions \
        python3-rosdep \
        git \
    && rm -rf /var/lib/apt/lists/*

# ---- 安装 Python 依赖 ----
RUN pip3 install --no-cache-dir \
    numpy opencv-python matplotlib open3d ultralytics

# ---- 安装 CARLA 0.9.15 ----
ENV CARLA_VERSION=0.9.15
RUN cd /tmp \
    && wget -q "https://carla-releases.s3.eu-west-3.amazonaws.com/Linux/CARLA_Linux_${CARLA_VERSION}.tar.gz" \
    && mkdir -p /opt/carla \
    && tar -xzf "CARLA_Linux_${CARLA_VERSION}.tar.gz" -C /opt/carla \
    && rm "CARLA_Linux_${CARLA_VERSION}.tar.gz" \
    && pip3 install /opt/carla/PythonAPI/carla/dist/carla-${CARLA_VERSION}*.egg

# ---- 安装 carla-ros-bridge ----
RUN cd /root/ros2_ws/src \
    && git clone --depth 1 https://github.com/carla-simulator/ros-bridge.git \
    && cd /root/ros2_ws \
    && bash -c "source /opt/ros/humble/setup.bash && colcon build"

# ---- 设置工作区 ----
RUN mkdir -p /root/ros2_ws/src
WORKDIR /root/ros2_ws

# ---- 环境变量 ----
ENV CARLA_ROOT=/opt/carla
ENV PATH="${CARLA_ROOT}/CarlaUE4.sh:${PATH}"
ENV LD_LIBRARY_PATH="${CARLA_ROOT}/CarlaUE4/Content/CarlaUE4/Lib/Linux:${LD_LIBRARY_PATH}"

# ---- 启动 CARLA Server ----
CMD ["/bin/bash", "-c", "source /opt/ros/humble/setup.bash && source /root/ros2_ws/install/setup.bash && /opt/carla/CarlaUE4.sh -quality-level=Low"]
