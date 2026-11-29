# 激光雷达 SLAM 建图

> 活页编号：RW-04-03
> 所属模块：模块四 定位与建图
> 建议课时：2 学时
> 难度等级：★★★
> 前置任务：RW-03-04 点云预处理与障碍物聚类、RW-04-01 坐标系与 TF 变换

---

## 【情境导入】

车辆开进一片陌生区域，没有高精地图——怎么办？SLAM（Simultaneous Localization and Mapping）让车辆"边走路边画地图"，同时用地图纠正自己的位置。本任务带你跑通激光雷达 SLAM 建图。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解 SLAM 核心思想（定位+建图同时进行）；知道点云配准（ICP）原理 |
| 技能 | 能用开源工具跑通建图；能保存并可视化点云地图 |
| 素养 | 理解"先建图、后定位"的工程逻辑 |

---

## 【知识准备】

**SLAM 是什么**
- SLAM = 同时定位与建图
- 车辆每走一步：① 用传感器估计自身位姿（定位）② 把周围环境建成地图（建图）
- 鸡生蛋、蛋生鸡：用当前地图算位姿，用新位姿更新地图

**点云配准（ICP）**
- ICP（Iterative Closest Point）：把两帧点云对齐的核心算法
- 思路：找最近点对 → 计算最优变换 → 重复迭代直到收敛
- 两帧对齐 = 车辆在这两帧之间的位移

**常用工具**
- Cartographer（Google）：激光雷达 + IMU SLAM，输出 2D/3D 栅格地图 + 点云地图
- LOAM（Lidar Odometry And Mapping）：纯激光雷达里程计，高频轻量
- RTAB-Map：支持 RGB-D + 激光雷达

---

## 【任务实施】

### 步骤 1｜用 Open3D 做点云配准（ICP 演示）

```python
#!/usr/bin/env python3
# 导入 Open3D 点云处理库
import open3d as o3d
# 导入 numpy
import numpy as np

# 生成两帧模拟点云（模拟车辆移动 1 米后的前后两帧）
def generate_two_frames():
    # 第一帧：车辆静止时扫描到的墙
    points1 = []
    for x in np.linspace(0, 5, 50):
        for y in np.linspace(0, 3, 30):
            z = 0
            noise = np.random.normal(0, 0.01, 3)
            points1.append([x, y, z] + noise.tolist())
    pcd1 = o3d.geometry.PointCloud()
    pcd1.points = o3d.utility.Vector3dVector(np.array(points1))
    pcd1.paint_uniform_color([1, 0, 0])  # 第一帧染红色

    # 第二帧：车辆前进 1 米（沿 x 轴）后的扫描
    points2 = []
    for x in np.linspace(0, 5, 50):
        for y in np.linspace(0, 3, 30):
            z = 0
            noise = np.random.normal(0, 0.01, 3)
            # 把第一帧的点整体平移（1.0, 0.1, 0.0）模拟车辆移动
            points2.append([x + 1.0, y + 0.1, z] + noise.tolist())
    pcd2 = o3d.geometry.PointCloud()
    pcd2.points = o3d.utility.Vector3dVector(np.array(points2))
    pcd2.paint_uniform_color([0, 1, 0])  # 第二帧染绿色

    return pcd1, pcd2

# 主程序
if __name__ == '__main__':
    # 生成两帧点云
    pcd1, pcd2 = generate_two_frames()
    print(f'第一帧点数: {len(pcd1.points)}')
    print(f'第二帧点数: {len(pcd2.points)}')

    # ---- 步骤 1：点云配准（ICP） ----
    # 初始猜测：认为车辆只移动了 (1.0, 0.1, 0.0)
    initial_transform = np.eye(4)
    initial_transform[:3, 3] = [1.0, 0.1, 0.0]
    # 执行点对点 ICP 配准
    reg_p2p = o3d.pipelines.registration.registration_icp(
        pcd2,             # 源点云（要变换的）
        pcd1,             # 目标点云（参考的）
        max_correspondence_distance=0.1,  # 最大对应点距离阈值（米）
        init=initial_transform,            # 初始变换矩阵
        estimation_method=o3d.pipelines.registration.TransformationEstimationPointToPoint()
    )
    # 输出配准结果
    print(f'配准 Fitness（匹配度）= {reg_p2p.fitness:.4f}')
    print(f'配准 RMSE（均方根误差）= {reg_p2p.inlier_rmse:.4f} m')
    # 打印 ICP 估计的变换矩阵
    print('ICP 估计的变换矩阵:\n', reg_p2p.transformation)

    # 把第二帧用 ICP 结果变换后叠加到第一帧上
    pcd2_transformed = pcd2.transform(reg_p2p.transformation)
    pcd2_transformed.paint_uniform_color([0, 0, 1])  # 变换后染蓝色

    # 可视化三帧
    o3d.visualization.draw_geometries(
        [pcd1, pcd2, pcd2_transformed],
        window_name='ICP 配准：红=第一帧, 绿=第二帧, 蓝=变换后叠加'
    )
```

### 步骤 2｜安装并运行 Cartographer（ROS2 版）

```bash
# 克隆 Cartographer ROS2 版本
cd ~/ros2_ws/src
git clone https://github.com/ros2-team/cartographer.git
git clone https://github.com/ros2-team/cartographer_ros.git
# 安装依赖
cd ~/ros2_ws && rosdep install --from-paths src --ignore-src -r -y
# 编译
colcon build --packages-select cartographer_ros
source install/setup.bash
# 启动 Cartographer（需激光雷达数据，可用 bag 回放或在线）
ros2 launch cartographer_ros demo_backpack_2d.launch.py
```

> 注：完整 Cartographer 配置较复杂（需配置 `.lua` 参数文件、传感器数据）。此处只展示启动命令与流程，完整配置需参考 Cartographer 官方文档。

### 步骤 3｜保存与查看地图

```python
#!/usr/bin/env python3
# 保存配准后的地图为 PCD 文件
import open3d as o3d

# 假设 pcd_combined 是已经配准融合后的完整地图点云
pcd_combined = o3d.geometry.PointCloud()
# （实际项目中是逐帧 ICP 叠加后的结果）
# 保存
o3d.io.write_point_cloud("slam_map.pcd", pcd_combined)
print('地图已保存为 slam_map.pcd')

# 也可以用 numpy 保存为 PLY 格式
o3d.io.write_point_cloud("slam_map.ply", pcd_combined)
print('地图已保存为 slam_map.ply')
```

### 步骤 4｜地图质量评估
- 视觉检查：重复区域是否对齐（墙、柱子是否连续）
- 定量：ICP fitness 越高越好（>0.9 为优），RMSE 越低越好（<0.05 m 为优）

---

## 【成果提交】

1. `slam_map.pcd`（配准后的点云地图）
2. ICP 配准结果截图（红/绿/蓝三帧叠加）
3. 配准指标（fitness、RMSE）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| ICP 配准可运行 | 30% | | | |
| fitness / RMSE 达标 | 25% | | | |
| 地图可视化正确 | 20% | | | |
| 报告完整 | 25% | | | |

---

## 【拓展提升】

- **衔接**：建图结果 → RW-06-05 场景库与 SIL 测试
- **岗课赛证**：定位建图岗、技能大赛"自动驾驶场景应用"
- **进阶**：完整跑通 Cartographer 2D/3D SLAM，接入真实激光雷达数据

---

## 【反思改进】

记录：ICP 配准依赖初始位姿猜测，如果初始猜测离真实值太远会怎样？如何解决？
