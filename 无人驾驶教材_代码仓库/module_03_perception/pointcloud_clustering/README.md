# RW-03-04 点云预处理与障碍物聚类

> 对应活页任务：RW-03-04
> 建议课时：4 学时 | 难度：★★★

## 功能

点云处理三步流水线：体素下采样 → RANSAC 地面分割 → DBSCAN 障碍物聚类 → 生成轴对齐包围盒。

## 依赖

```bash
pip install open3d numpy
```

## 运行

```bash
python3 pointcloud_cluster.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `synthetic_scene.pcd` | 生成的模拟点云 |
| 可视化窗口 | 地面（红）+ 障碍物聚类（彩色）+ 包围盒（绿） |

## 输入

默认使用**模拟点云**（地面 + 车辆方块 + 行人柱体）。换成真实数据：把 `generate_synthetic_point_cloud()` 替换为 `o3d.io.read_point_cloud('xxx.pcd')`。

## 关键参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `voxel_size` | 0.05 | 体素下采样大小（米） |
| `distance_threshold` | 0.05 | 地面分割阈值（米） |
| `eps` | 0.3 | 聚类邻域半径（米） |
| `min_points` | 10 | 每簇最少点数 |

## 对应活页

详见 `活页手册/模块三/RW-03-04_点云预处理与障碍物聚类.md`。