#!/usr/bin/env python3
"""
自动紧急制动（AEB）
对应活页任务：RW-06-03 自动紧急制动
功能：计算 TTC，分级制动（预警/预制动/紧急制动）
依赖：pip install carla numpy matplotlib
"""

# 导入 CARLA API
import carla
# 导入 numpy
import numpy as np
# 导入 time
import time
# 导入 math
import math
# 导入绘图
import matplotlib.pyplot as plt


class AEBController:
    """AEB 控制器"""

    def __init__(self):
        self.ttc_warning = 2.0    # 预警阈值（秒）
        self.ttc_pre_brake = 1.5  # 预制动阈值
        self.ttc_emergency = 0.8  # 紧急制动阈值
        self.reaction_time = 0.5

    def compute_brake(self, distance, ego_speed, lead_speed):
        """
        计算制动强度
        :param distance: 自车到前车距离（米）
        :param ego_speed: 自车速度（m/s）
        :param lead_speed: 前车速度（m/s）
        :return: (制动强度 0~1, TTC, 等级字符串)
        """
        rel_speed = max(ego_speed - lead_speed, 0.1)
        ttc = distance / rel_speed
        if ttc < self.ttc_emergency:
            return 1.0, ttc, 'EMERGENCY'
        elif ttc < self.ttc_pre_brake:
            return 0.5, ttc, 'PRE_BRAKE'
        elif ttc < self.ttc_warning:
            return 0.0, ttc, 'WARNING'
        else:
            return 0.0, ttc, 'SAFE'


if __name__ == '__main__':
    # 连接 CARLA
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    bp_lib = world.get_blueprint_library()
    # 生成自车
    vehicle_bp = bp_lib.find('vehicle.tesla.model3')
    spawn_points = world.get_map().get_spawn_points()
    ego = world.spawn_actor(vehicle_bp, spawn_points[0])
    # 生成前车（前方 30 米）
    lead_bp = bp_lib.find('vehicle.audi.tt')
    ego_tf = ego.get_transform()
    lead_loc = carla.Location(
        x=ego_tf.location.x + 30.0 * math.cos(math.radians(ego_tf.rotation.yaw)),
        y=ego_tf.location.y + 30.0 * math.sin(math.radians(ego_tf.rotation.yaw)),
        z=ego_tf.location.z)
    lead = world.spawn_actor(lead_bp, carla.Transform(lead_loc, ego_tf.rotation))
    # 设置速度
    tm = client.get_trafficmanager()
    lead.set_autopilot(True, tm.get_port())
    ego.set_autopilot(True, tm.get_port())
    # AEB 主循环
    aeb = AEBController()
    ttc_hist, brake_hist, dist_hist = [], [], []
    dt = 0.05
    print('AEB 开始运行...')
    try:
        for step in range(400):
            d = ego.get_location().distance(lead.get_location())
            ego_spd = ego.get_velocity().length()
            lead_spd = lead.get_velocity().length()
            brake, ttc, level = aeb.compute_brake(d, ego_spd, lead_spd)
            ego.apply_control(carla.VehicleControl(throttle=0.0, steer=0.0, brake=float(brake)))
            ttc_hist.append(ttc)
            brake_hist.append(brake)
            dist_hist.append(d)
            if step % 20 == 0:
                print(f'距离={d:.1f}m, TTC={ttc:.2f}s, 制动={level}, 强度={brake:.1f}')
            time.sleep(dt)
    except KeyboardInterrupt:
        print('用户中断')
    finally:
        # 绘制 TTC 曲线
        t_vals = np.arange(len(ttc_hist)) * dt
        fig, axes = plt.subplots(3, 1, figsize=(10, 10))
        axes[0].plot(t_vals, ttc_hist, 'b-', linewidth=2, label='TTC')
        axes[0].axhline(0.8, color='r', linestyle='--', label='紧急制动')
        axes[0].axhline(1.5, color='orange', linestyle='--', label='预制动')
        axes[0].axhline(2.0, color='g', linestyle='--', label='预警')
        axes[0].set_ylabel('TTC / s')
        axes[0].set_title('AEB 碰撞时间 TTC 曲线')
        axes[0].legend()
        axes[0].grid(True)
        axes[1].plot(t_vals, dist_hist, 'k-', linewidth=2)
        axes[1].set_ylabel('距离 / m')
        axes[1].set_title('自车与前车距离')
        axes[1].grid(True)
        axes[2].plot(t_vals, brake_hist, 'r-', linewidth=2)
        axes[2].set_ylabel('制动强度')
        axes[2].set_xlabel('时间 / s')
        axes[2].set_title('制动强度响应')
        axes[2].grid(True)
        plt.tight_layout()
        plt.savefig('aeb_result.png', dpi=150)
        plt.show()
        ego.destroy()
        lead.destroy()
        print('AEB 结束，已保存 aeb_result.png')
