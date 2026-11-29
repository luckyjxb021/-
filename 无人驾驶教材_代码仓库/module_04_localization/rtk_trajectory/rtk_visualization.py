#!/usr/bin/env python3
"""
RTK 轨迹生成与误差可视化
对应活页任务：RW-04-02 GNSS-RTK 定位实践
功能：模拟 GNSS 轨迹→转 ENU→绘制轨迹图+误差分析图
依赖：pip install numpy matplotlib
"""

# 导入 matplotlib 绘图库
import matplotlib.pyplot as plt
# 导入 numpy 数值计算库
import numpy as np


def generate_trajectory():
    """
    生成模拟 GNSS 轨迹数据
    :return: lat, lon, fix_status, speed 的 numpy 数组
    """
    lat, lon, fix_status, speed = [], [], [], []
    # 起点（上海附近）
    lat0, lon0 = 31.2304, 121.4737
    # 模拟行驶 200 秒，每秒 10 米（36 km/h）
    for i in range(200):
        d = i * 10.0
        # 经纬度增量（1 度 ≈ 111 km）
        dlat = d * np.cos(np.radians(45)) / 111000
        dlon = d * np.sin(np.radians(45)) / (111000 * np.cos(np.radians(lat0)))
        # 加入 RTK 厘米级噪声（±2cm）
        lat.append(lat0 + dlat + np.random.normal(0, 0.02 / 111000))
        lon.append(lon0 + dlon + np.random.normal(0, 0.02 / 111000))
        # 前 150 点固定解，后 50 点浮动解（模拟遮挡）
        fix_status.append(4 if i < 150 else 5)
        speed.append(36.0)
    return np.array(lat), np.array(lon), np.array(fix_status), np.array(speed)


def plot_trajectory(lat, lon, fix, save_path='rtk_trajectory.png'):
    """绘制轨迹图 + 误差分析图"""
    # 以起点为参考，转 ENU 平面坐标
    e = (lon - lon[0]) * 111000 * np.cos(np.radians(lat[0]))  # 东向
    n = (lat - lat[0]) * 111000                                # 北向
    # 创建双子图
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8))
    # 子图 1：轨迹图
    colors = ['green' if f == 4 else 'orange' for f in fix]
    ax1.scatter(e, n, c=colors, s=3)
    ax1.scatter(e[0], n[0], c='blue', s=100, marker='*', label='起点')
    ax1.scatter(e[-1], n[-1], c='red', s=100, marker='X', label='终点')
    ax1.set_xlabel('东向 / m')
    ax1.set_ylabel('北向 / m')
    ax1.set_title('RTK 车辆轨迹（绿=固定解, 橙=浮动解）')
    ax1.axis('equal')
    ax1.grid(True)
    ax1.legend()
    # 子图 2：误差分析
    ideal_e = np.linspace(e[0], e[-1], len(e))
    ideal_n = np.linspace(n[0], n[-1], len(n))
    errors = np.sqrt((e - ideal_e) ** 2 + (n - ideal_n) ** 2)
    ax2.plot(errors, 'g-', label='定位误差')
    ax2.axhline(0.02, color='red', linestyle='--', label='RTK 固定解 2cm 精度线')
    ax2.axhline(0.1, color='orange', linestyle='--', label='浮动解 10cm 线')
    ax2.set_xlabel('采样点序号')
    ax2.set_ylabel('误差 / m')
    ax2.set_title('RTK 定位误差随时间变化')
    ax2.legend()
    ax2.grid(True)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.show()
    return errors


if __name__ == '__main__':
    lat, lon, fix, speed = generate_trajectory()
    errors = plot_trajectory(lat, lon, fix)
    print(f'轨迹总长度: {np.sum(np.sqrt(np.diff(e)**2 + np.diff(n)**2)) if len(errors)>1 else 0:.1f} m')
    print(f'平均定位误差: {errors.mean()*100:.2f} cm')
    print(f'最大定位误差: {errors.max()*100:.2f} cm')
