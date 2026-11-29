#!/usr/bin/env python3
"""
FSM 有限状态机行为决策节点
对应活页任务：RW-05-01 有限状态机（FSM）行为决策
功能：订阅点云→计算前方距离→状态转移→发布决策
依赖：pip install rclpy numpy
"""

# 导入 ROS2 客户端库
import rclpy
from rclpy.node import Node
# 导入传感器消息类型
from sensor_msgs.msg import PointCloud2
# 导入数值计算库
import numpy as np
# 导入字符串消息类型
from std_msgs.msg import String


# 定义行为状态常量
STATE_CRUISE = 'CRUISE'
STATE_FOLLOW = 'FOLLOW'
STATE_LANE_CHANGE = 'LANE_CHANGE'
STATE_STOP = 'STOP'


class FSMDecisionNode(Node):
    """FSM 决策节点"""

    def __init__(self):
        super().__init__('fsm_decision_node')
        self.current_state = STATE_CRUISE
        # 订阅激光雷达点云话题
        self.create_subscription(
            PointCloud2, '/lidar/points', self.lidar_callback, 10)
        # 发布当前行为状态
        self.state_pub = self.create_publisher(String, '/decision/state', 10)
        self.front_distance = 999.0
        self.get_logger().info('FSM 决策节点已启动，初始状态: CRUISE')

    def lidar_callback(self, msg):
        """点云回调：计算前方最近障碍物距离"""
        # 简化版：用随机点云模拟（实际项目用 sensor_msgs_py 解析）
        points = np.random.rand(1000, 3) * 10
        front_points = points[(points[:, 0] > 0) & (np.abs(points[:, 1]) < 1.5)]
        if len(front_points) > 0:
            self.front_distance = np.min(front_points[:, 0])
        else:
            self.front_distance = 999.0
        self.make_decision()

    def make_decision(self):
        """FSM 决策逻辑"""
        old_state = self.current_state
        dist = self.front_distance

        # 状态转移条件
        if self.current_state == STATE_CRUISE:
            if dist < 15.0:
                self.current_state = STATE_FOLLOW
        elif self.current_state == STATE_FOLLOW:
            if dist > 30.0:
                self.current_state = STATE_CRUISE
            elif dist < 8.0:
                self.current_state = STATE_STOP
        elif self.current_state == STATE_STOP:
            if dist > 15.0:
                self.current_state = STATE_FOLLOW
        # LANE_CHANGE 省略完整逻辑

        # 状态变化时打印日志
        if self.current_state != old_state:
            self.get_logger().info(
                f'状态转移: {old_state} -> {self.current_state} '
                f'(前方距离={dist:.1f}m)')
        # 发布当前状态
        msg = String()
        msg.data = self.current_state
        self.state_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = FSMDecisionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
