#!/usr/bin/env python3
"""
TF2 坐标变换广播节点
对应活页任务：RW-02-00 ROS2 基础
功能：发布 "base_link -> camera_link" 的变换关系
"""

# 导入 ROS2 客户端库
import rclpy
from rclpy.node import Node
# 导入 TF2 广播器（用于发布坐标系变换）
from tf2_ros import TransformBroadcaster
# 导入几何变换消息类型
from geometry_msgs.msg import TransformStamped


class TFBroadcaster(Node):
    """TF 广播节点：周期性发布 base_link -> camera_link 变换"""

    def __init__(self):
        # 初始化节点
        super().__init__('tf_broadcaster')
        # 创建 TF 广播器
        self.tf_broadcaster = TransformBroadcaster(self)
        # 创建定时器：每 0.1 秒发布一次变换
        self.timer = self.create_timer(0.1, self.publish_tf)

    def publish_tf(self):
        """发布 "base_link -> camera_link" 的变换"""
        # 创建变换消息
        t = TransformStamped()
        # 设置时间戳
        t.header.stamp = self.get_clock().now().to_msg()
        # 父坐标系：车辆中心 base_link
        t.header.frame_id = 'base_link'
        # 子坐标系：相机 camera_link
        t.child_frame_id = 'camera_link'
        # 平移：相机在车辆坐标系中的位置（米）
        t.transform.translation.x = 2.0   # 前方 2 米
        t.transform.translation.y = 0.0   # 左右居中
        t.transform.translation.z = 1.5   # 高度 1.5 米
        # 旋转：单位四元数（无旋转）
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0
        # 广播变换
        self.tf_broadcaster.sendTransform(t)


def main(args=None):
    """主程序入口"""
    rclpy.init(args=args)
    node = TFBroadcaster()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
