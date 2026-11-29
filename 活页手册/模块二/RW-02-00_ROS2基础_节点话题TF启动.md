# ROS2 基础：节点、话题、TF、launch

> 活页编号：RW-02-00
> 所属模块：模块二 传感器与标定 + ROS2
> 建议课时：4 学时
> 难度等级：★★★
> 定位：模块三至模块六所有实践的前置基础

---

## 【情境导入】

你拿到一辆"虚拟测试车"：相机节点每 33ms 发一帧图像，目标检测节点订阅图像并输出检测框，控制模块订阅检测框并输出转向指令。它们怎么互相传数据？本任务让你搭起这条"通信链路"。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 说明 ROS2 与 ROS1 的区别；解释节点、话题、服务、参数、TF 的概念 |
| 技能 | 能写发布者 / 订阅者节点；能用 `ros2 topic echo` 调试；能写 launch 文件；能用 TF2 发布坐标变换 |
| 素养 | 养成"节点解耦、接口清晰"的工程习惯 |

---

## 【知识准备】

- **ROS2 是什么**：机器人 / 自动驾驶的**通信中间件**（"神经系统"），本身不产生传感器数据
- **核心概念**：
  - 节点（Node）：一个独立的功能进程
  - 话题（Topic）：节点间通过发布 / 订阅传递数据（异步、多对多）
  - 服务（Service）：一问一答（同步）
  - 参数（Param）：运行时的配置值
  - TF2：坐标系之间的变换关系（"传感器在车辆哪个位置"）
- **ROS2 vs ROS1**：DDS 通信、无 master、支持实时、生命周期管理
- **安装**：Ubuntu 22.04 + ROS2 Humble（`sudo apt install ros-humble-desktop`）
- **工作区**：`src`（源码）→ `build`（编译产物）→ `install`（安装），用 `colcon build` 编译

---

## 【任务实施】

### 步骤 1｜创建功能包与节点

```bash
# 在工作区 src 下创建功能包，依赖 rclpy（Python 客户端库）
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --dependencies rclpy my_perception
```

新建 `my_perception/my_perception/camera_node.py`（相机发布节点）：

```python
#!/usr/bin/env python3
# 导入 ROS2 的 Python 客户端库（rclpy）和节点基类
import rclpy
# 从 rclpy.node 模块导入 Node 类，所有节点都继承它
from rclpy.node import Node
# 导入标准消息类型 String（这里用字符串模拟"检测框"数据）
from std_msgs.msg import String

# 定义相机节点类，继承 Node 基类
class CameraNode(Node):
    # 构造函数，节点名 camera_node
    def __init__(self):
        # 调用父类 Node 的构造函数，初始化 ROS2 节点
        super().__init__('camera_node')
        # 创建发布者：话题名为 /camera/image，消息类型 String，队列深度 10
        self.publisher_ = self.create_publisher(String, '/camera/image', 10)
        # 创建定时器：每 0.033 秒（约 30Hz）回调一次 publish_image
        self.timer = self.create_timer(0.033, self.publish_image)

    # 定时器回调函数：周期性发布"图像"
    def publish_image(self):
        # 创建一条 String 消息，实际项目中是图像（sensor_msgs/Image）
        msg = String()
        # 写入模拟数据
        msg.data = 'frame_001'
        # 发布消息到话题 /camera/image
        self.publisher_.publish(msg)

# 主程序入口
def main(args=None):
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

# 只有直接运行本文件时才执行 main
if __name__ == '__main__':
    main()
```

### 步骤 2｜写订阅节点

新建 `my_perception/my_perception/detector_node.py`（目标检测订阅节点）：

```python
#!/usr/bin/env python3
# 导入 ROS2 Python 客户端库
import rclpy
# 导入节点基类
from rclpy.node import Node
# 导入 String 消息类型（与发布端一致）
from std_msgs.msg import String

# 定义检测节点类
class DetectorNode(Node):
    # 构造函数，节点名 detector_node
    def __init__(self):
        # 初始化 ROS2 节点
        super().__init__('detector_node')
        # 创建订阅者：订阅 /camera/image，收到消息后回调 listener_callback，队列深度 10
        self.subscription = self.create_subscription(
            String, '/camera/image', self.listener_callback, 10)
        # 创建发布者：话题 /detector/boxes，用于输出检测框
        self.publisher_ = self.create_publisher(String, '/detector/boxes', 10)

    # 收到图像话题消息时的回调
    def listener_callback(self, msg):
        # 打印收到的图像数据（实际是图像帧标识）
        self.get_logger().info(f'收到图像: {msg.data}')
        # 创建检测框消息（模拟输出"车 x=100,y=200"）
        box = String()
        box.data = f'box:{msg.data}'
        # 发布检测框
        self.publisher_.publish(box)

# 主程序入口
def main(args=None):
    # 初始化 ROS2
    rclpy.init(args=args)
    # 创建检测节点
    node = DetectorNode()
    # 循环运行
    rclpy.spin(node)
    # 清理
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### 步骤 3｜编译与运行

```bash
# 回到工作区根目录
cd ~/ros2_ws
# 编译（生成 build 和 install）
colcon build --packages-select my_perception
# 加载环境
source install/setup.bash
# 终端 1：运行相机节点
ros2 run my_perception camera_node
# 终端 2：运行检测节点
ros2 run my_perception detector_node
# 终端 3：查看检测框话题
ros2 topic echo /detector/boxes
```

### 步骤 4｜launch 文件（一次启动多节点）

新建 `my_perception/launch/perception.launch.py`：

```python
#!/usr/bin/env python3
# 导入 launch 相关模块
from launch import LaunchDescription
# 导入启动单个 Python 节点的动作
from launch_ros.actions import Node

# 定义 launch 描述
def generate_launch_description():
    # 返回 LaunchDescription，包含要启动的所有节点
    return LaunchDescription([
        # 启动相机节点（包 my_perception，节点 camera_node）
        Node(package='my_perception', executable='camera_node', name='camera_node'),
        # 启动检测节点
        Node(package='my_perception', executable='detector_node', name='detector_node'),
    ])
```

一键启动：

```bash
ros2 launch my_perception perception.launch.py
```

### 步骤 5｜TF2 坐标变换

新建 `my_perception/my_perception/tf_node.py`（发布"相机相对车辆的位置"）：

```python
#!/usr/bin/env python3
# 导入 ROS2 客户端库
import rclpy
# 导入节点基类
from rclpy.node import Node
# 导入 TF2 广播器，用于发布坐标系变换
from tf2_ros import TransformBroadcaster
# 导入几何变换消息类型
from geometry_msgs.msg import TransformStamped
# 导入时间戳类型
import time

# 定义 TF 发布节点
class TFBroadcaster(Node):
    def __init__(self):
        # 初始化节点
        super().__init__('tf_broadcaster')
        # 创建 TF 广播器
        self.tf_broadcaster = TransformBroadcaster(self)
        # 创建定时器，每 0.1 秒发布一次变换
        self.timer = self.create_timer(0.1, self.publish_tf)

    # 发布 "base_link -> camera_link" 的变换
    def publish_tf(self):
        # 创建变换消息
        t = TransformStamped()
        # 设置时间戳（这里用当前时间，实际项目用传感器时间）
        t.header.stamp = self.get_clock().now().to_msg()
        # 父坐标系：车辆中心
        t.header.frame_id = 'base_link'
        # 子坐标系：相机
        t.child_frame_id = 'camera_link'
        # 平移：相机在车辆坐标系中的位置（米）
        t.transform.translation.x = 2.0   # 前方 2 米
        t.transform.translation.y = 0.0   # 左右居中
        t.transform.translation.z = 1.5   # 高度 1.5 米
        # 旋转：这里用单位四元数表示无旋转（实际项目用 tf_transformations 计算）
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0
        # 广播变换
        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    node = TFBroadcaster()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

查看 TF 树：

```bash
ros2 run tf2_ros tf2_echo base_link camera_link
```

---

## 【成果提交】

1. 可运行的双节点 demo（`camera_node.py` + `detector_node.py`）
2. `perception.launch.py`（一键启动两个节点）
3. `tf_node.py` + `tf2_echo` 输出截图
4. 一段 100 字说明："节点 / 话题 / TF 各解决了什么问题"

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 双节点通信可运行 | 30% | | | |
| launch 一键启动 | 20% | | | |
| TF 变换正确发布 | 20% | | | |
| 说明文档清晰 | 15% | | | |
| 工程规范（命名/注释） | 15% | | | |

---

## 【拓展提升】

- **1+X**：对接《智能网联汽车检测与运维》"ROS 系统搭建"考核点
- **岗课赛证**：技能大赛"自动驾驶场景应用"赛项基础操作
- **进阶**：把模拟数据换成真实 `sensor_msgs/Image` 和 `sensor_msgs/PointCloud2`

---

## 【反思改进】

记录：节点解耦相比"一个大程序做完所有事"有什么好处？
