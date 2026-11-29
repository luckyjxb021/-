# GNSS-RTK 定位实践

> 活页编号：RW-04-02
> 所属模块：模块四 定位与建图
> 建议课时：2 学时
> 难度等级：★★
> 前置任务：RW-02-05 GNSS/RTK 与 IMU（已会解析 NMEA）

---

## 【情境导入】

车队要记录一次完整试车的轨迹：起点在哪、走了哪些路、速度多快。本任务用 RTK 高精度定位数据，把车辆轨迹画到地图上，并分析定位精度。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解 RTK 厘米级精度来源；知道坐标系转换（WGS84 → ENU） |
| 技能 | 能把 GNSS 日志转成轨迹图；能分析定位误差 |
| 素养 | 培养"数据驱动"的定位分析能力 |

---

## 【知识准备】

- **RTK 原理**：基站 + 流动站同时收卫星信号，基站算出误差修正量实时发给流动站，消除大气误差与卫星钟差 → 精度从米级提升到厘米级
- **RTK 状态**（NMEA `$GPGGA` 第 7 个字段）：
  - 0：无效定位
  - 1：单点定位（米级）
  - 2：差分定位（DGPS，亚米级）
  - 4：RTK 固定解（厘米级）← 无人驾驶必需
  - 5：RTK 浮动解（分米级）
- **坐标系转换**：GNSS 输出 WGS84 经纬度，本地规划需要 ENU（东-北-天）局部平面坐标

---

## 【任务实施】

### 步骤 1｜准备 GNSS 日志数据

用 RW-02-05 的解析脚本读取 `$GPGGA` 报文（模拟数据即可）。

### 步骤 2｜完整轨迹可视化

```python
#!/usr/bin/env python3
# 导入 matplotlib 绘图库
import matplotlib.pyplot as plt
# 导入 numpy
import numpy as np

# 定义：模拟一段 GNSS 轨迹（实际项目从日志读取）
def generate_trajectory():
    # 存储轨迹点
    lat, lon, fix_status, speed = [], [], [], []
    # 起点经纬度（上海附近）
    lat0, lon0 = 31.2304, 121.4737
    # 模拟车辆沿直线行驶 200 米，每秒记录一次
    for i in range(200):
        # 每 1 秒移动 10 米（36 km/h）
        d = i * 10.0
        # 把米转成经纬度增量（1 度 ≈ 111 km）
        dlat = d * np.cos(np.radians(45)) / 111000  # 北向 45° 方向
        dlon = d * np.sin(np.radians(45)) / (111000 * np.cos(np.radians(lat0)))
        # 加入噪声模拟 RTK 厘米级误差（±2cm）
        noise_lat = np.random.normal(0, 0.02 / 111000)
        noise_lon = np.random.normal(0, 0.02 / 111000)
        lat.append(lat0 + dlat + noise_lat)
        lon.append(lon0 + dlon + noise_lon)
        # RTK 状态：前 150 点固定解（4），后 50 点浮动解（5）模拟进入遮挡区
        fix_status.append(4 if i < 150 else 5)
        speed.append(36.0)  # 恒速 36 km/h
    # 转成 numpy 数组返回
    return np.array(lat), np.array(lon), np.array(fix_status), np.array(speed)

# 主程序
if __name__ == '__main__':
    # 生成轨迹数据
    lat, lon, fix, speed = generate_trajectory()
    # 以起点为参考点，转 ENU 平面坐标
    e = (lon - lon[0]) * 111000 * np.cos(np.radians(lat[0]))   # 东向（米）
    n = (lat - lat[0]) * 111000                                  # 北向（米）
    # 创建画布（两个子图：轨迹图 + 状态图）
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8))
    # ---- 子图 1：轨迹图 ----
    # 用不同颜色区分 RTK 状态：固定解绿色、浮动解橙色
    colors = ['green' if f == 4 else 'orange' for f in fix]
    ax1.scatter(e, n, c=colors, s=3)
    # 标注起点和终点
    ax1.scatter(e[0], n[0], c='blue', s=100, marker='*', label='起点')
    ax1.scatter(e[-1], n[-1], c='red', s=100, marker='X', label='终点')
    ax1.set_xlabel('东向 / m')
    ax1.set_ylabel('北向 / m')
    ax1.set_title('RTK 车辆轨迹（绿=固定解, 橙=浮动解）')
    ax1.axis('equal')
    ax1.grid(True)
    ax1.legend()
    # ---- 子图 2：定位误差分析 ----
    # 理想轨迹：无噪声的直线
    ideal_e = np.linspace(e[0], e[-1], len(e))
    ideal_n = np.linspace(n[0], n[-1], len(n))
    # 计算每个点到理想轨迹的距离（简化为垂直偏差）
    errors = np.sqrt((e - ideal_e) ** 2 + (n - ideal_n) ** 2)
    ax2.plot(errors, 'g-', label='定位误差')
    ax2.axhline(0.02, color='red', linestyle='--', label='RTK 固定解 2cm 精度线')
    ax2.axhline(0.1, color='orange', linestyle='--', label='浮动解 10cm 线')
    ax2.set_xlabel('采样点序号')
    ax2.set_ylabel('误差 / m')
    ax2.set_title('RTK 定位误差随时间变化')
    ax2.legend()
    ax2.grid(True)
    # 保存图像
    plt.tight_layout()
    plt.savefig('rtk_trajectory.png', dpi=150)
    plt.show()
    # 输出统计
    print(f'轨迹总长度: {np.sum(np.diff(e) ** 2 + np.diff(n) ** 2) ** 0.5:.1f} m')
    print(f'平均定位误差: {errors.mean() * 100:.2f} cm')
    print(f'最大定位误差: {errors.max() * 100:.2f} cm')
```

### 步骤 3｜ROS2 集成（订阅 GNSS 话题）

```python
#!/usr/bin/env python3
# 导入 ROS2 客户端库
import rclpy
from rclpy.node import Node
# 导入 NavSatFix 消息（GNSS 标准消息）
from sensor_msgs.msg import NavSatFix

# 定义 GNSS 订阅节点
class GnssSubscriber(Node):
    def __init__(self):
        # 初始化节点
        super().__init__('gnss_subscriber')
        # 订阅 /gnss/fix 话题（NavSatFix 类型）
        self.create_subscription(
            NavSatFix, '/gnss/fix', self.fix_callback, 10)
        # 存储轨迹点的列表
        self.lat_hist, self.lon_hist = [], []

    # 收到定位消息的回调
    def fix_callback(self, msg):
        # 提取经纬度
        self.lat_hist.append(msg.latitude)
        self.lon_hist.append(msg.longitude)
        # 打印状态信息（status.status: -1=无定位, 0=单点, 1=差分, 2=RTK）
        status = msg.status.status
        self.get_logger().info(
            f'经纬度=({msg.latitude:.6f}, {msg.longitude:.6f}), '
            f'精度={msg.position_covariance[0]:.3f}m, 状态={status}')

def main(args=None):
    rclpy.init(args=args)
    node = GnssSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## 【成果提交】

1. `rtk_trajectory.png`（轨迹图 + 误差分析图）
2. 统计数据（轨迹长度、平均误差、最大误差）
3. ROS2 GNSS 订阅节点截图

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 轨迹图正确 | 30% | | | |
| 误差分析合理 | 25% | | | |
| ROS2 节点可运行 | 25% | | | |
| 报告规范 | 20% | | | |

---

## 【拓展提升】

- **衔接**：定位结果 → RW-04-03 SLAM 建图
- **岗课赛证**：定位算法岗、1+X 检测与运维

---

## 【反思改进】

记录：为什么车辆进入隧道时定位会降级为"浮动解"？如何应对？
