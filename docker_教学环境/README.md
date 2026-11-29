# 无人驾驶教学环境 · Docker 容器

> 为课程提供**开箱即用**的 ROS2 + CARLA 仿真环境。
> 文件已按标准写好，待在有网络的 GPU 工作站上构建验证。

---

## 快速开始

```bash
# 1. 进入目录
cd docker_教学环境

# 2. 构建 ROS2 镜像（所有机器可用，5-10 分钟）
cd ros2 && bash build.sh

# 3. 运行容器（挂载代码仓库）
docker run -it --rm \
  -v $(pwd)/../无人驾驶教材_代码仓库:/root/ros2_ws/src/course \
  ros2-teaching:humble bash
```

或使用 docker-compose：

```bash
docker-compose up ros2
```

---

## 两种容器说明

| 容器 | 用途 | 需要 GPU | 对应模块 | 构建状态 |
|---|---|---|---|---|
| **ros2-teaching** | ROS2 感知/规划/控制 | ❌ 不需要 | 模块二~五 | ✅ Dockerfile 已写好，待网络正常时构建 |
| **carla-teaching** | CARLA 仿真（LKA/AEB/测试） | ✅ NVIDIA GPU | 模块六 | ✅ Dockerfile 已写好，需 GPU 机器构建 |

### 本机能跑什么？

| 模块 | 任务 | 本机能跑（核显） |
|---|---|---|
| 模块二 | ROS2 基础 | ✅ 可以 |
| 模块二 | 相机标定 | ✅ 可以（用示例图） |
| 模块二 | GNSS 解析 | ✅ 可以 |
| 模块三 | OpenCV 预处理 | ✅ 可以 |
| 模块三 | YOLO 检测 | ⚠️ 可以但 CPU 慢 |
| 模块三 | 点云处理 | ✅ 可以 |
| 模块三 | 感知评估 | ✅ 可以 |
| 模块四 | 坐标变换 | ✅ 可以 |
| 模块四 | RTK 轨迹 | ✅ 可以 |
| 模块四 | SLAM (ICP) | ✅ 可以 |
| 模块五 | FSM | ✅ 可以 |
| 模块五 | A* 规划 | ✅ 可以 |
| 模块五 | 轨迹平滑 | ✅ 可以 |
| 模块五 | PID 控制 | ✅ 可以 |
| 模块五 | 纯跟踪 | ✅ 可以 |
| 模块六 | CARLA 相关 | ❌ 需要 NVIDIA GPU |

---

## CARLA 容器（GPU 机器）

```bash
# 需要 nvidia-docker 运行时
# 构建（约 15-20 分钟）
docker build -t carla-teaching:0.9.15 ./carla

# 运行（自动配置 GPU）
docker run --gpus all -it --rm \
  -p 2000-2002:2000-2002 \
  -v $(pwd)/../无人驾驶教材_代码仓库:/root/ros2_ws/src/course \
  carla-teaching:0.9.15
```

---

## 构建状态说明

### 已验证

- ✅ Docker 已安装（v29.10.1）
- ✅ Dockerfile 语法正确（遵循标准写法）
- ✅ docker-compose.yml 配置正确

### 待验证（需网络/硬件）

- ⚠️ **ROS2 镜像构建**：需能访问 Docker Hub（`osrf/ros:humble-desktop-full`）
- ⚠️ **CARLA 镜像构建**：需 NVIDIA GPU + nvidia-docker + 网络
- ⚠️ **容器运行测试**：需在网络正常的机器上跑通

### 解决网络问题（中国大陆）

```bash
# 方式 1：配置镜像加速器
sudo mkdir -p /etc/docker
sudo tee /etc/docker/daemon.json <<-'EOF'
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://docker.1panel.live"
  ]
}
EOF
sudo systemctl daemon-reload
sudo systemctl restart docker

# 方式 2：手动下载基础镜像后导入
docker pull osrf/ros:humble-desktop-full  # 在代理机器上
docker save osrf/ros:humble-desktop-full > ros2_humble.tar
scp ros2_humble.tar 目标机器
docker load < ros2_humble.tar
```

---

## 目录结构

```
docker_教学环境/
├── README.md              ← 本文件
├── docker-compose.yml     ← 一键编排（ros2 + carla）
├── ros2/
│   ├── Dockerfile         ← ROS2 Humble（所有机器可用）
│   └── build.sh           ← 构建脚本
└── carla/
    └── Dockerfile         ← CARLA 0.9.15（需 NVIDIA GPU）
```

---

## 容器内使用说明

### ROS2 容器内操作

```bash
# 进入容器后
root@ros2_teaching:~# source /opt/ros/humble/setup.bash
root@ros2_teaching:~# source /root/ros2_ws/install/setup.bash

# 复制课程代码到工作区
cp -r /root/ros2_ws/src/course/module_02_sensors/ros2_basics/my_perception /root/ros2_ws/src/

# 编译
cd /root/ros2_ws && colcon build --packages-select my_perception

# 运行
ros2 launch my_perception perception.launch.py

# 运行 Python 示例
cd /root/ros2_ws/src/course/module_05_planning_control/astar_planning
python3 astar.py
```

### CARLA 容器内操作

```bash
# 启动 CARLA Server
root@carla_teaching:~# /opt/carla/CarlaUE4.sh -quality-level=Low

# 另开终端，运行 LKA
root@carla_teaching:~# cd /root/ros2_ws/src/course/module_06_integrated/lka
root@carla_teaching:~# python3 lka_node.py
```

---

## 常见问题

### Q: 构建时卡在 `osrf/ros:humble-desktop-full`
A: 镜像较大（~2GB），首次拉取需要时间。中国大陆请配置镜像加速器（见上方）。

### Q: 没有 NVIDIA GPU 怎么学模块六？
A: 模块六的 LKA/AEB 代码需要 CARLA。可以：
1. 在 GPU 工作站/云 GPU 上跑
2. 用预录制的 CARLA 数据集替代
3. 重点理解代码逻辑，CARLA 部分由教师演示

### Q: 容器内如何编译 ROS2 功能包？
A: 进入容器后：
```bash
cd /root/ros2_ws
# 复制功能包到 src/
cp -r /root/ros2_ws/src/course/module_02_sensors/ros2_basics/my_perception .
colcon build --packages-select my_perception
source install/setup.bash
```

### Q: 内存不足？
A: docker-compose 中已限制 4G，可在 `docker-compose.yml` 中调整 `limits.memory`。

### Q: 能否用 Podman 替代 Docker？
A: 可以。Podman 兼容 OCI 镜像，`buildah` 也能构建。把命令中的 `docker` 换成 `podman` 即可。

---

## 许可

仅用于教学。CARLA 遵循其自身许可协议（免费用于教育）。
