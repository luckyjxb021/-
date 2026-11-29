#!/usr/bin/env python3
"""
相机发布节点
对应活页任务：RW-02-00 ROS2 基础
功能：每 33ms 向 /camera/image 话题发布一帧"图像"（字符串模拟）
"""

# 导入 ROS2 的 Python 客户端库（rclpy）和节点基类
import rclpy
from rclpy.node import Node
# 导入标准消息类型 String（用字符串模拟"检测框"数据）
from std_msgs.msg import String


class CameraNode(Node):
    """相机节点：周期性发布图像数据"""

    def __init__(self):
        # 调用父类 Node 的构造函数，初始化 ROS2 节点
        super().__init__('camera_node')
        # 创建发布者：话题名为 /camera/image，消息类型 String，队列深度 10
        self.publisher_ = self.create_publisher(String, '/camera/image', 10)
        # 创建定时器：每 0.033 秒（约 30Hz）回调一次 publish_image
        self.timer = self.create_timer(0.033, self.publish_image)
        # 帧计数器
        self.frame_count = 0

    def publish_image(self):
        """定时器回调：周期性发布"图像" """
        # 创建一条 String 消息（实际项目中是 sensor_msgs/Image）
        msg = String()
        # 写入模拟数据（带帧号）
        self.frame_count += 1
        msg.data = f'frame_{self.frame_count:04d}'
        # 发布消息到话题 /camera/image
        self.publisher_.publish(msg)


def main(args=None):
    """主程序入口"""
    # 初始化 ROS2 通信
    rclpy.init(args=args)
    # 创建 CameraNode 节点实例
    node = CameraNode()
    # 进入循环，持续处理定时器与回调（按 Ctrl+C 退出）
    rclpy.spin(node)
    # 退出时销毁节点
    node.destroy_node()
    # 关闭 ROS2 通信
    rclpy.shutdown()


if __name__ == '__main__':
    main()
