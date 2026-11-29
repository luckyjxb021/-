#!/usr/bin/env python3
"""
ICP 点云配准演示
对应活页任务：RW-04-03 激光雷达 SLAM 建图
功能：生成两帧点云→点对点 ICP 配准→可视化
依赖：pip install open3d numpy
"""

# 导入 Open3D 点云处理库
import open3d as o3d
# 导入 numpy 数值计算库
import numpy as np


def generate_two_frames():
    """生成两帧模拟点云（模拟车辆移动前后的扫描）"""
    points1, points2 = [], []
    # 第一帧：扫描墙面
    for x in np.linspace(0, 5, 50):
        for y in np.linspace(0, 3, 30):
            noise = np.random.normal(0, 0.01, 3)
            points1.append([x, y, 0] + noise.tolist())
    pcd1 = o3d.geometry.PointCloud()
    pcd1.points = o3d.utility.Vector3dVector(np.array(points1))
    pcd1.paint_uniform_color([1, 0, 0])  # 红色
    # 第二帧：车辆前进 1m 后的扫描
    for x in np.linspace(0, 5, 50):
        for y in np.linspace(0, 3, 30):
            noise = np.random.normal(0, 0.01, 3)
            points2.append([x + 1.0, y + 0.1, 0] + noise.tolist())
    pcd2 = o3d.geometry.PointCloud()
    pcd2.points = o3d.utility.Vector3dVector(np.array(points2))
    pcd2.paint_uniform_color([0, 1, 0])  # 绿色
    return pcd1, pcd2


def icp_register(source, target, initial_transform=None):
    """点对点 ICP 配准"""
    if initial_transform is None:
        initial_transform = np.eye(4)
    # 执行 ICP
    reg_p2p = o3d.pipelines.registration.registration_icp(
        source, target,
        max_correspondence_distance=0.1,
        init=initial_transform,
        estimation_method=o3d.pipelines.registration.TransformationEstimationPointToPoint()
    )
    print(f'配准 Fitness = {reg_p2p.fitness:.4f}')
    print(f'配准 RMSE = {reg_p2p.inlier_rmse:.4f} m')
    return reg_p2p


def save_map(pcd, filename='slam_map.pcd'):
    """保存点云地图"""
    o3d.io.write_point_cloud(filename, pcd)
    print(f'地图已保存为 {filename}')


if __name__ == '__main__':
    # 生成两帧
    pcd1, pcd2 = generate_two_frames()
    print(f'第一帧: {len(pcd1.points)} 点, 第二帧: {len(pcd2.points)} 点')
    # ICP 配准
    initial_tf = np.eye(4)
    initial_tf[:3, 3] = [1.0, 0.1, 0.0]
    result = icp_register(pcd2, pcd1, initial_tf)
    # 变换后叠加
    pcd2_tf = pcd2.transform(result.transformation)
    pcd2_tf.paint_uniform_color([0, 0, 1])  # 蓝色
    # 可视化
    o3d.visualization.draw_geometries(
        [pcd1, pcd2, pcd2_tf],
        window_name='ICP 配准：红=第一帧, 绿=第二帧, 蓝=变换后'
    )
    # 保存融合地图
    combined = pcd1 + pcd2_tf
    save_map(combined)
