#!/usr/bin/env python3
"""
点云预处理与障碍物聚类
对应活页任务：RW-03-04 点云预处理与障碍物聚类
功能：生成模拟点云→体素下采样→RANSAC地面分割→DBSCAN聚类→包围盒
依赖：pip install open3d numpy
"""

# 导入 Open3D 点云处理库
import open3d as o3d
# 导入 numpy 数值计算库
import numpy as np


def generate_synthetic_point_cloud():
    """生成模拟点云（地面 + 车辆 + 行人）"""
    points = []
    # 地面（平坦平面，加噪声）
    for x in np.linspace(-5, 5, 50):
        for y in np.linspace(0, 10, 100):
            z = 0 + np.random.normal(0, 0.02)
            points.append([x, y, z])
    # 车辆障碍物（方块）
    for x in np.linspace(-0.5, 0.5, 10):
        for y in np.linspace(2, 4, 20):
            for z in np.linspace(0, 1.5, 15):
                points.append([x, y, z])
    # 行人障碍物（细长柱体）
    for x in np.linspace(-0.2, 0.2, 5):
        for y in np.linspace(6, 7, 5):
            for z in np.linspace(0, 1.7, 17):
                points.append([x, y, z])
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(np.array(points))
    return pcd


def voxel_downsample(pcd, voxel_size=0.05):
    """体素下采样"""
    downsampled = pcd.voxel_down_sample(voxel_size=voxel_size)
    print(f'下采样: {len(pcd.points)} → {len(downsampled.points)} 点')
    return downsampled


def segment_ground(pcd, distance_threshold=0.05):
    """RANSAC 地面分割"""
    plane_model, inliers = pcd.segment_plane(
        distance_threshold=distance_threshold,
        ransac_n=3,
        num_iterations=1000
    )
    ground = pcd.select_by_index(inliers)
    obstacles = pcd.select_by_index(inliers, invert=True)
    ground.paint_uniform_color([1, 0, 0])   # 红色 = 地面
    obstacles.paint_uniform_color([0, 0, 1])  # 蓝色 = 障碍物
    return ground, obstacles, plane_model


def cluster_obstacles(obstacle_pcd, eps=0.3, min_points=10):
    """DBSCAN 聚类"""
    obstacle_pcd.estimate_normals(
        search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.5, max_nn=30))
    labels = np.array(obstacle_pcd.cluster_dbscan(eps=eps, min_points=min_points))
    max_label = labels.max()
    print(f'检测到 {max_label + 1} 个障碍物簇')
    # 为每个簇分配随机颜色
    colors = np.random.uniform(0, 1, size=(max_label + 1, 3))
    point_colors = np.zeros((len(labels), 3))
    for i in range(len(labels)):
        point_colors[i] = colors[labels[i]] if labels[i] >= 0 else [0.5, 0.5, 0.5]
    obstacle_pcd.colors = o3d.utility.Vector3dVector(point_colors)
    return obstacle_pcd, labels


def get_bounding_boxes(pcd, labels):
    """为每个聚类簇生成轴对齐包围盒"""
    bboxes = []
    max_label = labels.max()
    for i in range(max_label + 1):
        cluster = pcd.select_by_index(np.where(labels == i)[0])
        bbox = cluster.get_axis_aligned_bounding_box()
        bbox.color = [0, 1, 0]  # 绿色包围盒
        bboxes.append(bbox)
    return bboxes


if __name__ == '__main__':
    # 生成模拟点云
    pcd = generate_synthetic_point_cloud()
    # 下采样
    pcd_down = voxel_downsample(pcd)
    # 地面分割
    ground, obstacles, model = segment_ground(pcd_down)
    # 聚类
    clustered, labels = cluster_obstacles(obstacles)
    # 包围盒
    bboxes = get_bounding_boxes(obstacles, labels)
    # 可视化
    o3d.visualization.draw_geometries(
        [ground, clustered] + bboxes,
        window_name='地面(红) + 障碍物聚类 + 包围盒(绿)'
    )
    o3d.io.write_point_cloud("synthetic_scene.pcd", pcd)
    print('点云已保存为 synthetic_scene.pcd')
