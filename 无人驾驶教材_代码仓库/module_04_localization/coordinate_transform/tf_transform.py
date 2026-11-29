#!/usr/bin/env python3
"""
坐标变换：欧拉角→旋转矩阵→齐次变换矩阵→四元数
对应活页任务：RW-04-01 坐标系与 TF 变换
依赖：pip install numpy scipy matplotlib
"""

# 导入 numpy 数值计算库
import numpy as np
# 导入 scipy 旋转工具（用于四元数转换）
from scipy.spatial.transform import Rotation as R
# 导入 matplotlib 绘图
import matplotlib.pyplot as plt


def euler_to_rotmatrix(roll, pitch, yaw):
    """
    根据欧拉角（弧度）生成旋转矩阵
    :param roll:  绕 X 轴旋转（弧度）
    :param pitch: 绕 Y 轴旋转（弧度）
    :param yaw:   绕 Z 轴旋转（弧度）
    :return: 3×3 旋转矩阵
    """
    # 绕 X 轴旋转
    Rx = np.array([
        [1, 0, 0],
        [0, np.cos(roll), -np.sin(roll)],
        [0, np.sin(roll), np.cos(roll)]
    ])
    # 绕 Y 轴旋转
    Ry = np.array([
        [np.cos(pitch), 0, np.sin(pitch)],
        [0, 1, 0],
        [-np.sin(pitch), 0, np.cos(pitch)]
    ])
    # 绕 Z 轴旋转
    Rz = np.array([
        [np.cos(yaw), -np.sin(yaw), 0],
        [np.sin(yaw), np.cos(yaw), 0],
        [0, 0, 1]
    ])
    # 组合旋转：R = Rz * Ry * Rx
    return Rz @ Ry @ Rx


def build_transform(roll, pitch, yaw, tx, ty, tz):
    """
    构建 4×4 齐次变换矩阵
    :return: 4×4 变换矩阵（旋转 + 平移）
    """
    R = euler_to_rotmatrix(roll, pitch, yaw)
    T = np.eye(4)       # 先创建单位矩阵
    T[:3, :3] = R       # 左上 3×3 填入旋转矩阵
    T[:3, 3] = [tx, ty, tz]  # 右侧填入平移向量
    return T


def euler_to_quaternion(roll, pitch, yaw):
    """欧拉角转四元数（ROS2 TF 标准格式 [x, y, z, w]）"""
    rot = R.from_euler('xyz', [roll, pitch, yaw])
    return rot.as_quat()  # 返回 [x, y, z, w]


if __name__ == '__main__':
    # 定义车辆相对于世界的位姿
    T_map_to_base = build_transform(0, 0, 0.1, 100.0, 50.0, 0.0)
    # 相机相对于车辆的位姿
    T_base_to_cam = build_transform(0, 0, 0, 2.0, 0.0, 1.5)
    # 世界→相机总变换
    T_map_to_cam = T_map_to_base @ T_base_to_cam
    print('世界→车辆变换:\n', T_map_to_base)
    print('车辆→相机变换:\n', T_base_to_cam)
    print('世界→相机变换:\n', T_map_to_cam)
    # 验证：相机原点在世界坐标中的位置
    cam_origin = np.array([0, 0, 0, 1.0])
    world_pos = T_map_to_cam @ cam_origin
    print(f'相机在世界坐标中的位置: ({world_pos[0]:.1f}, {world_pos[1]:.1f}, {world_pos[2]:.1f})')
    # 四元数转换验证
    quat = euler_to_quaternion(0, 0, 0.1)
    print(f'四元数: x={quat[0]:.4f}, y={quat[1]:.4f}, z={quat[2]:.4f}, w={quat[3]:.4f}')
    R_back = R.from_quat(quat).as_matrix()
    print('旋转矩阵回验误差:', np.max(np.abs(R_back - T_map_to_base[:3, :3])))
