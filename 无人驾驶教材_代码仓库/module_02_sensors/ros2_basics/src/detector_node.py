#!/usr/bin/env python3
"""
目标检测订阅节点
对应活页任务：RW-02-00 ROS2 基础
功能：订阅 /camera/image，模拟目标检测，输出到 /detector/boxes
"""

# 导入 ROS2 客户端库
import rclpy
from rclpy.node import Node
# 导入 String 消息类型（与发布端一致）
from std_msgs.msg import String


class DetectorNode(Node):
    """检测节点：订阅图像，发布检测框"""

    def __init__(self):
        # 初始化 ROS2 节点
        super().__init__('detector_node')
        # 创建订阅者：订阅 /camera/image，收到消息后回调 listener_callback
        self.subscription = self.create_subscription(
            String, '/camera/image', self.listener_callback, 10)
        # 创建发布者：话题 /detector/boxes，用于输出检测框
        self.publisher_ = self.create_publisher(String, '/detector/boxes', 10)

    def listener_callback(self, msg):
        """收到图像话题消息时的回调"""
        # 打印收到的图像数据
        self.get_logger().info(f'收到图像: {msg.data}')
        # 创建检测框消息（模拟输出"车 x=100,y=200"）
        box = String()
        box.data = f'box:{msg.data}'
        # 发布检测框
        self.publisher_.publish(box)


def main(args=None):
    """主程序入口"""
    rclpy.init(args=args)
    node = DetectorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
