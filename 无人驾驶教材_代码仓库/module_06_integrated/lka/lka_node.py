#!/usr/bin/env python3
"""
车道保持辅助（LKA）
对应活页任务：RW-06-02 车道保持辅助
功能：CARLA 中通过图像检测车道线，PID 控制横向保持
依赖：pip install carla numpy opencv-python rclpy
"""

# 导入 CARLA 客户端 API
import carla
# 导入 numpy 数值计算库
import numpy as np
# 导入 time
import time
# 导入 threading
import threading
# 导入 ROS2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class SimplePID:
    """简化 PID 控制器（横向控制用）"""

    def __init__(self, Kp, Ki, Kd):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.last_error = 0.0
        self.integral = 0.0

    def update(self, error, dt):
        """更新 PID，返回控制量"""
        P = self.Kp * error
        self.integral += error * dt
        self.integral = np.clip(self.integral, -5.0, 5.0)
        I = self.Ki * self.integral
        D = self.Kd * (error - self.last_error) / dt
        self.last_error = error
        return P + I + D


def detect_lane_center(image):
    """车道线检测，返回 CTE（米）和可视化图像"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)
    h, w = edges.shape
    mask = np.zeros_like(edges)
    pts = np.array([[(int(w*0.1), h), (int(w*0.4), int(h*0.6)),
                     (int(w*0.6), int(h*0.6)), (int(w*0.9), h)]], dtype=np.int32)
    cv2.fillPoly(mask, pts, 255)
    roi = cv2.bitwise_and(edges, mask)
    lines = cv2.HoughLinesP(roi, 1, np.pi/180, 50, minLineLength=50, maxLineGap=20)
    left_xs, right_xs = [], []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if x2 == x1:
                continue
            slope = (y2 - y1) / (x2 - x1)
            if slope < 0 and x1 < w / 2:
                left_xs.append((x1 + x2) / 2)
            elif slope > 0 and x1 > w / 2:
                right_xs.append((x1 + x2) / 2)
    if left_xs and right_xs:
        lane_center_x = (np.mean(left_xs) + np.mean(right_xs)) / 2.0
    elif left_xs:
        lane_center_x = np.mean(left_xs) + w * 0.15
    elif right_xs:
        lane_center_x = np.mean(right_xs) - w * 0.15
    else:
        lane_center_x = w / 2.0
    cte_px = lane_center_x - w / 2.0
    cte_m = cte_px * 0.05  # 简化：1px ≈ 0.05m
    return cte_m, roi


# 导入 cv2（放在函数后避免循环导入）
import cv2


def main():
    """LKA 主程序"""
    # 连接 CARLA
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    bp_lib = world.get_blueprint_library()
    # 生成自车
    vehicle_bp = bp_lib.find('vehicle.tesla.model3')
    spawn = world.get_map().get_spawn_points()[0]
    vehicle = world.spawn_actor(vehicle_bp, spawn)
    # 开启交通管理器
    traffic_manager = client.get_trafficmanager()
    traffic_manager.set_global_distance_to_leading_vehicle(5.0)
    # PID 初始化
    pid = SimplePID(Kp=1.5, Ki=0.1, Kd=0.05)
    # ROS2 节点（后台线程）
    rclpy.init(args=None)
    latest_frame = [None]

    class CameraSubscriber(Node):
        def __init__(self):
            super().__init__('camera_subscriber')
            self.create_subscription(
                Image, '/carla/ego_vehicle/rgb_front/image',
                lambda msg: latest_frame.__setitem__(0, msg.data), 10)

    ros_node = CameraSubscriber()
    ros_thread = threading.Thread(target=lambda: rclpy.spin(ros_node), daemon=True)
    ros_thread.start()
    print('LKA 开始运行，按 Ctrl+C 停止')
    try:
        dt = 0.05
        for step in range(400):
            if latest_frame[0] is None:
                time.sleep(dt)
                continue
            frame = np.array(latest_frame[0], dtype=np.uint8).reshape(600, 800, 3)
            cte, vis = detect_lane_center(frame)
            steering = pid.update(cte, dt)
            steering = np.clip(steering, -0.5, 0.5)
            vehicle.apply_control(carla.VehicleControl(
                throttle=0.3, steer=float(steering), brake=0.0))
            if step % 20 == 0:
                print(f'步骤={step}, CTE={cte:.3f}m, 转角={steering:.4f}rad')
            time.sleep(dt)
    except KeyboardInterrupt:
        print('用户中断')
    finally:
        vehicle.destroy()
        ros_node.destroy_node()
        rclpy.shutdown()
        print('LKA 结束')


if __name__ == '__main__':
    main()
