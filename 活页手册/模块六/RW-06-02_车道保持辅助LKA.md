# 车道保持辅助（LKA）

> 活页编号：RW-06-02
> 所属模块：模块六 综合项目（CARLA + ROS2）
> 建议课时：4 学时
> 难度等级：★★★★
> 前置任务：RW-03-03 车道线检测、RW-05-04 PID 控制、RW-06-01 CARLA 环境搭建

---

## 【情境导入】

在高速公路上开车，最累的是保持车道不跑偏。车道保持辅助（LKA）就是自动帮你"握着方向盘"——检测车道线，计算偏离量，用 PID 控制转向修正。本任务在 CARLA 中实现完整的 LKA 闭环。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解感知→决策→控制的闭环结构；知道车道偏离角的计算 |
| 技能 | 能在 CARLA 中用图像做车道检测；能通过 PID 控制车辆保持车道 |
| 素养 | 理解"一个完整的自动驾驶功能需要感知+控制协同" |

---

## 【知识准备】

**LKA 闭环结构**

```
CARLA 摄像头 → 车道线检测 → 计算车道中心偏差 → PID → 转向角 → CARLA 车辆控制
```

**车道偏离角（Cross Track Error, CTE）**
- 车辆中心与车道中心线的垂直距离
- CTE > 0 表示偏右，< 0 表示偏左
- PID 的目标是把 CTE 控制到接近 0

---

## 【任务实施】

### 步骤 1｜CARLA LKA 完整实现

```python
#!/usr/bin/env python3
# 导入 CARLA 客户端 API
import carla
# 导入 ROS2 客户端库（用于接收 ros-bridge 发布的图像话题）
import rclpy
from rclpy.node import Node
# 导入图像消息类型
from sensor_msgs.msg import Image
# 导入 OpenCV 图像处理
import cv2
import numpy as np
# 导入 threading（用于 ROS2 spin 和 CARLA 主循环并行）
import threading
import time

# ---- 全局变量：存储最新的图像帧 ----
latest_frame = None  # 全局图像缓存，供 CARLA 主循环读取

# 定义 ROS2 图像订阅节点
class CameraSubscriber(Node):
    def __init__(self):
        # 初始化节点
        super().__init__('camera_subscriber')
        # 订阅 CARLA 相机话题（通过 ros-bridge 发布）
        self.create_subscription(
            Image, '/carla/ego_vehicle/rgb_front/image', self.image_callback, 10)

    # 收到图像消息时的回调
    def image_callback(self, msg):
        global latest_frame
        # 把 ROS2 图像消息转成 OpenCV 格式（BGR）
        # height, width, encoding
        h, w = msg.height, msg.width
        # 提取像素数据（bgr8 格式）
        data = np.array(msg.data, dtype=np.uint8).reshape(h, w, 3)
        # 保存到全局变量
        latest_frame = data

# ---- PID 控制器（复用 RW-05-04 逻辑）----
class SimplePID:
    def __init__(self, Kp, Ki, Kd):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.last_error = 0.0
        self.integral = 0.0

    def update(self, error, dt):
        # 比例
        P = self.Kp * error
        # 积分（限幅）
        self.integral += error * dt
        self.integral = np.clip(self.integral, -5.0, 5.0)
        I = self.Ki * self.integral
        # 微分
        D = self.Kd * (error - self.last_error) / dt
        self.last_error = error
        return P + I + D

# ---- 车道线检测（复用 RW-03-03 逻辑）----
def detect_lane_center(image):
    # 灰度化
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # 高斯去噪
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    # Canny 边缘检测
    edges = cv2.Canny(blur, 50, 150)
    # ROI 提取（图像下半部分梯形区域）
    h, w = edges.shape
    mask = np.zeros_like(edges)
    pts = np.array([[(int(w*0.1), h), (int(w*0.4), int(h*0.6)),
                     (int(w*0.6), int(h*0.6)), (int(w*0.9), h)]], dtype=np.int32)
    cv2.fillPoly(mask, pts, 255)
    roi = cv2.bitwise_and(edges, mask)
    # 霍夫直线检测
    lines = cv2.HoughLinesP(roi, 1, np.pi/180, 50, minLineLength=50, maxLineGap=20)
    # 提取左右线中点，计算车道中心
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
    # 车道中心 x 坐标
    if left_xs and right_xs:
        lane_center_x = (np.mean(left_xs) + np.mean(right_xs)) / 2.0
    elif left_xs:
        lane_center_x = np.mean(left_xs) + w * 0.15
    elif right_xs:
        lane_center_x = np.mean(right_xs) - w * 0.15
    else:
        lane_center_x = w / 2.0  # 没检测到，假设在中间
    # CTE：图像中心与车道中心的偏差（像素）
    cte = lane_center_x - w / 2.0
    # 转成实际偏差（米）—— 假设 FOV=90°，宽度 800px ≈ 视场宽度
    # 简化：1px ≈ 0.05m（在检测距离处）
    cte_m = cte * 0.05
    return cte_m, image, lane_center_x

# ---- 主程序：LKA 闭环 ----
def main():
    # 1. 连接 CARLA
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    bp_lib = world.get_blueprint_library()

    # 2. 生成自车
    vehicle_bp = bp_lib.find('vehicle.tesla.model3')
    spawn = world.get_map().get_spawn_points()[0]
    vehicle = world.spawn_actor(vehicle_bp, spawn)

    # 3. 开启交通管理器（让前车行驶）
    traffic_manager = client.get_trafficmanager()
    traffic_manager.set_global_distance_to_leading_vehicle(5.0)
    traffic_manager.auto_lane_change(vehicle, False)  # 不变道

    # 4. PID 初始化
    pid = SimplePID(Kp=1.5, Ki=0.1, Kd=0.05)

    # 5. ROS2 节点（后台线程运行）
    rclpy.init(args=None)
    ros_node = CameraSubscriber()
    ros_thread = threading.Thread(target=lambda: rclpy.spin(ros_node), daemon=True)
    ros_thread.start()
    print('ROS2 订阅节点已启动')

    # 6. LKA 主循环
    dt = 0.05  # 控制周期 50ms（20 Hz）
    print('LKA 开始运行，按 Ctrl+C 停止')
    try:
        for step in range(400):  # 运行 20 秒
            # 获取最新图像
            if latest_frame is None:
                time.sleep(dt)
                continue
            # 车道检测
            cte, vis_img, center_x = detect_lane_center(latest_frame)
            # PID 计算转向角
            steering = pid.update(cte, dt)
            # 限制转角范围 [-0.5, 0.5] 弧度（约 ±30°）
            steering = np.clip(steering, -0.5, 0.5)
            # 控制 CARLA 车辆：施加转向角 + 恒定速度
            vehicle.apply_control(carla.VehicleControl(
                throttle=0.3,  # 恒定油门 30%
                steer=float(steering),
                brake=0.0
            ))
            # 每 20 步打印一次状态
            if step % 20 == 0:
                print(f'步骤={step}, CTE={cte:.3f}m, 转角={steering:.4f}rad')
            time.sleep(dt)
    except KeyboardInterrupt:
        print('用户中断')
    finally:
        # 清理
        vehicle.destroy()
        ros_node.destroy_node()
        rclpy.shutdown()
        print('LKA 结束，已清理')

if __name__ == '__main__':
    main()
```

### 步骤 2｜录制对比视频

```bash
# CARLA 自带录制功能：在启动时加 -record 参数
./CarlaUE4.sh -quality-level=Low -record
# 录制的文件在 CarlaUE4/Saved/recordings/ 下
# 可导出为 MP4 用于报告
```

### 步骤 3｜评价效果
- 视觉：车辆是否在车道内行驶（偏出 ≤ 0.3m 为合格）
- 转角记录：是否有剧烈振荡（说明 PID 参数需调）

---

## 【成果提交】

1. LKA 运行录屏（至少 10 秒）
2. CTE 与转角时间序列图
3. 参数调优记录（Kp/Ki/Kd 至少 3 组）
4. 效果评价（是否保持车道）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 代码可运行 | 25% | | | |
| 车道检测正确 | 25% | | | |
| PID 控制有效（CTE 收敛） | 25% | | | |
| 录屏与报告 | 15% | | | |
| 参数调优记录 | 10% | | | |

---

## 【拓展提升】

- **衔接**：LKA → RW-06-03 AEB（同车不同功能模块）
- **岗课赛证**：规控算法岗、技能大赛"自动驾驶场景应用"
- **进阶**：加入深度学习车道检测（LaneNet / CLRNet）替换传统方法

---

## 【反思改进】

记录：PID 在弯道中的表现如何？纯跟踪能否替代 PID 做横向控制？
