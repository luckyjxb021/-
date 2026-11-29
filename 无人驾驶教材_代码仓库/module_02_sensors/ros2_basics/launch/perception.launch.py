#!/usr/bin/env python3
"""
ROS2 launch 文件：一键启动相机节点 + 检测节点 + TF 广播
对应活页任务：RW-02-00 ROS2 基础
使用方法：ros2 launch my_perception perception.launch.py
"""

# 导入 launch 相关模块
from launch import LaunchDescription
# 导入启动单个 Python 节点的动作
from launch_ros.actions import Node


def generate_launch_description():
    """定义 launch 描述：包含要启动的所有节点"""
    return LaunchDescription([
        # 启动相机节点（包 my_perception，节点 camera_node）
        Node(
            package='my_perception',
            executable='camera_node',
            name='camera_node',
            output='screen'  # 输出到终端屏幕
        ),
        # 启动检测节点
        Node(
            package='my_perception',
            executable='detector_node',
            name='detector_node',
            output='screen'
        ),
        # 启动 TF 广播节点
        Node(
            package='my_perception',
            executable='tf_node',
            name='tf_broadcaster',
            output='screen'
        ),
    ])
