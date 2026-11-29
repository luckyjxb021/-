# GNSS/RTK 与 IMU 组合定位

> 活页编号：RW-02-05
> 所属模块：模块二 传感器与标定 + ROS2
> 建议课时：2 学时
> 难度等级：★★

---

## 【情境定位】

车辆定位靠什么？单用 GNSS 在隧道、高楼间会"飘"或丢星；单用 IMU 短时间准但会漂移。本任务讲清两者如何互补，并学会解析 GNSS 数据。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 说明 GNSS 原理与 RTK 差分定位；解释 IMU 惯性导航；理解松 / 紧耦合组合 |
| 技能 | 能解析 NMEA 报文；能把经纬度转为平面坐标并可视化 |
| 素养 | 理解"互补融合"提升定位鲁棒性 |

---

## 【知识准备】

**GNSS / RTK**
- GNSS（GPS / 北斗等）：卫星测距定位，单点精度约 1–5 m
- RTK（实时动态差分）：地面基站发差分修正，精度可达 **厘米级**
- 局限：隧道 / 高楼间遮挡，信号多路径，更新频率低（5–20 Hz）

**IMU（惯性测量单元）**
- 三轴加速度计 + 三轴陀螺仪，测加速度和角速度
- 通过积分推算位姿，高频（100–1000 Hz）
- 局限：误差随时间累积（漂移），不能长时间独立使用

**组合定位（互补）**
- GNSS 低频但长期准，IMU 高频但短期漂移 → 融合后高频且准确
- 松耦合：各自独立解算，结果用卡尔曼滤波融合
- 紧耦合：原始观测量联合解算（更复杂、更鲁棒）
- 融合方法：扩展卡尔曼滤波（EKF）→ 详见 RW-03-05 与 RW-04-04

---

## 【任务实施】

### 步骤 1｜解析 NMEA 报文

GNSS 模块通过串口输出 NMEA 0183 协议报文，以 `$GPGGA`（定位信息）为例：

```python
#!/usr/bin/env python3
# 导入解析 NMEA 报文所需的 re（正则）模块
import re
# 导入 numpy 用于坐标转换
import numpy as np

# 定义解析 GGA 报文的函数
def parse_gga(line):
    # 按逗号切分报文
    fields = line.split(',')
    # 判断是否为 GGA 报文
    if fields[0] != '$GPGGA':
        return None
    # 提取纬度（ddmm.mmmm 格式）
    lat_raw = fields[2]
    # 纬度半球 N/S
    lat_dir = fields[3]
    # 提取经度（dddmm.mmmm 格式）
    lon_raw = fields[4]
    # 经度半球 E/W
    lon_dir = fields[5]
    # 提取定位状态：0=无效，1=单点定位，2=差分，4=RTK 固定解
    fix = fields[6]
    # 提取海拔高度
    altitude = float(fields[9]) if fields[9] else 0.0
    # 把 ddmm.mmmm 转为十进制度
    lat = int(lat_raw[:2]) + float(lat_raw[2:]) / 60.0
    # 根据半球符号调整纬度方向
    if lat_dir == 'S':
        lat = -lat
    # 把 dddmm.mmmm 转为十进制度
    lon = int(lon_raw[:3]) + float(lon_raw[3:]) / 60.0
    # 根据半球符号调整经度方向
    if lon_dir == 'W':
        lon = -lon
    # 返回解析结果字典
    return {'lat': lat, 'lon': lon, 'fix': fix, 'alt': altitude}

# 读取并解析 GNSS 日志文件
def read_gnss_log(path):
    # 存储所有解析结果的列表
    records = []
    # 逐行读取
    with open(path, 'r') as f:
        for line in f:
            # 解析一行
            rec = parse_gga(line.strip())
            # 若有效则加入列表
            if rec:
                records.append(rec)
    return records

# 主程序
if __name__ == '__main__':
    # 读取日志文件
    records = read_gnss_log('gnss_log.txt')
    # 打印定位状态：fix=4 表示 RTK 固定解（厘米级）
    for r in records[:5]:
        print(f"纬度={r['lat']:.6f}, 经度={r['lon']:.6f}, 状态={r['fix']}, 海拔={r['alt']}m")
```

### 步骤 2｜经纬度转平面坐标（ENU）

GNSS 是经纬度（球面），规划控制需要平面坐标，常用 ENU（东北天）转换：

```python
#!/usr/bin/env python3
# 导入 numpy
import numpy as np

# 定义经纬度转 ENU 的函数（局部平面坐标）
def latlon_to_enu(lat, lon, lat0, lon0):
    # WGS84 地球长半轴（米）
    a = 6378137.0
    # 第一偏心率平方
    e2 = 6.69437999014e-3
    # 参考纬度（弧度）
    lat0_rad = np.radians(lat0)
    # 当前纬度（弧度）
    lat_rad = np.radians(lat)
    # 经度差（弧度）
    dlon = np.radians(lon - lon0)
    # 子午圈半径
    N0 = a / np.sqrt(1 - e2 * np.sin(lat0_rad) ** 2)
    # 东向坐标（米）
    e = N0 * np.cos(lat0_rad) * dlon
    # 北向坐标（米）
    n = N0 * (lat_rad - lat0_rad)
    # 返回东、北坐标
    return e, n

# 主程序
if __name__ == '__main__':
    # 参考点（起点）
    lat0, lon0 = 31.2304, 121.4737
    # 一组测试点
    points = [(31.2305, 121.4738), (31.2306, 121.4739)]
    # 逐点转换并打印
    for lat, lon in points:
        e, n = latlon_to_enu(lat, lon, lat0, lon0)
        print(f"东={e:.2f}m, 北={n:.2f}m")
```

### 步骤 3｜可视化轨迹

```python
#!/usr/bin/env python3
# 导入 matplotlib 绘图库
import matplotlib.pyplot as plt
# 导入 numpy
import numpy as np

# 假设已经有一组 ENU 坐标（东 e、北 n）
e = np.array([0, 5, 10, 15, 20])   # 东向
n = np.array([0, 3, 8, 12, 18])   # 北向
# 创建画布
plt.figure(figsize=(6, 6))
# 画轨迹线
plt.plot(e, n, 'b-o', label='车辆轨迹')
# 标注起点和终点
plt.scatter(e[0], n[0], c='green', s=100, label='起点')
plt.scatter(e[-1], n[-1], c='red', s=100, label='终点')
# 标题与轴标签
plt.title('车辆 ENU 轨迹')
plt.xlabel('东向 / m')
plt.ylabel('北向 / m')
# 等比例显示
plt.axis('equal')
# 显示网格
plt.grid(True)
# 显示图例
plt.legend()
# 保存图片
plt.savefig('trajectory.png')
# 显示
plt.show()
```

### 步骤 4｜理解时间同步
说明：GNSS（10 Hz）与 IMU（100 Hz）融合时，必须先**时间对齐**（用 ROS2 的 `message_filters` 或时间戳插值）。

---

## 【成果提交】

1. NMEA 解析脚本（可解析 `$GPGGA`）
2. 经纬度 → ENU 转换脚本
3. 车辆轨迹可视化图

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| NMEA 解析正确 | 30% | | | |
| 坐标转换正确 | 25% | | | |
| 轨迹可视化清晰 | 20% | | | |
| 时间同步理解 | 25% | | | |

---

## 【拓展提升】

- **衔接**：GNSS+IMU 融合定位是 RW-04-04 的内容
- **岗课赛证**：定位建图岗、1+X 检测与运维

---

## 【反思改进】

记录：为什么隧道里 GNSS 会失效？IMU 如何"补位"？融合后还有什么误差？
