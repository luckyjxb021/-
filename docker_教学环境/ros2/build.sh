#!/bin/bash
# ROS2 教学环境构建脚本
# 用法：bash build.sh
# 构建时间：约 5-10 分钟（取决于网络）

set -e

echo "===== ROS2 教学镜像构建 ====="
echo "基础镜像：osrf/ros:humble-desktop-full"
echo ""

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 未运行，请先启动 Docker"
    exit 1
fi

# 构建镜像
IMAGE_NAME="ros2-teaching"
TAG="humble"

echo "开始构建镜像 ${IMAGE_NAME}:${TAG}..."
docker build \
    -t ${IMAGE_NAME}:${TAG} \
    --build-arg HTTP_PROXY="${HTTP_PROXY:-}" \
    --build-arg HTTPS_PROXY="${HTTPS_PROXY:-}" \
    .

echo ""
echo "✅ 构建完成！"
echo ""
echo "运行方式："
echo "  # 方式 1：直接进入容器"
echo "  docker run -it --rm ros2-teaching:humble bash"
echo ""
echo "  # 方式 2：挂载代码仓库（推荐）"
echo "  docker run -it --rm -v \$(pwd)/../无人驾驶教材_代码仓库:/root/ros2_ws/src/course \\"
echo "         ros2-teaching:humble bash"
echo ""
echo "  # 方式 3：使用 docker-compose（见根目录 docker-compose.yml）"
echo "  docker-compose up ros2"
