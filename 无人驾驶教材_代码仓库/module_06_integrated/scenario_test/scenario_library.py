#!/usr/bin/env python3
"""
场景库构建与 SIL 测试
对应活页任务：RW-06-04 场景库构建与 SIL 测试验证
功能：参数化生成场景库 → 批量 SIL 测试 → 输出报告
依赖：pip install carla numpy json csv itertools
"""

# 导入 itertools（生成参数组合）
import itertools
# 导入 json
import json
# 导入 csv
import csv
# 导入 time
import time
# 导入 math
import math
# 导入 CARLA
import carla


def generate_scenario_library(config):
    """
    生成场景库（笛卡尔积组合）
    :param config: 参数字典，如 {'road_type': ['highway','urban'], 'weather': ['clear','rain']}
    :return: 场景列表
    """
    keys = list(config.keys())
    combinations = list(itertools.product(*[config[k] for k in keys]))
    scenarios = []
    for idx, combo in enumerate(combinations):
        scenario = dict(zip(keys, combo))
        scenario['id'] = f'S{idx:03d}'
        scenarios.append(scenario)
    return scenarios


def run_single_scenario(client, world, scenario):
    """
    运行单个场景测试
    :return: 测试结果字典
    """
    bp_lib = world.get_blueprint_library()
    # 设置天气
    weather_map = {
        'clear': carla.WeatherParameters.ClearNoon,
        'rain': carla.WeatherParameters.HardRainNoon,
        'fog': carla.WeatherParameters.WetCloudySunset,
    }
    world.set_weather(weather_map.get(scenario['weather'], carla.WeatherParameters.ClearNoon))
    # 生成自车
    vehicle_bp = bp_lib.find('vehicle.tesla.model3')
    spawn = world.get_map().get_spawn_points()[0]
    ego = world.spawn_actor(vehicle_bp, spawn)
    # 生成障碍物
    obstacle_bp = bp_lib.find('vehicle.audi.tt' if scenario['obstacle_type'] == 'vehicle'
                              else 'walker.pedestrian.0001')
    ego_loc = ego.get_transform().location
    ego_rot = ego.get_transform().rotation
    obs_loc = carla.Location(
        x=ego_loc.x + 30.0 * math.cos(math.radians(ego_rot.yaw)),
        y=ego_loc.y + 30.0 * math.sin(math.radians(ego_rot.yaw)),
        z=ego_loc.z)
    obstacle = world.spawn_actor(obstacle_bp, carla.Transform(obs_loc, ego_rot))
    # 模拟行驶
    collision = False
    min_distance = 999.0
    dt = 0.1
    for _ in range(100):
        cur_dist = ego.get_location().distance(obstacle.get_location())
        min_distance = min(min_distance, cur_dist)
        if cur_dist < 5.0:
            ego.apply_control(carla.VehicleControl(brake=1.0))
        else:
            ego.apply_control(carla.VehicleControl(throttle=0.5, steer=0.0))
        if cur_dist < 2.0:
            collision = True
            break
        time.sleep(dt)
    # 判定
    passed = (not collision) and (min_distance > 3.0)
    result = {
        'scenario_id': scenario['id'],
        'road_type': scenario['road_type'],
        'weather': scenario['weather'],
        'ego_speed': scenario['ego_speed'],
        'obstacle': scenario['obstacle_type'],
        'min_distance_m': round(min_distance, 2),
        'collision': collision,
        'passed': passed,
    }
    # 清理
    ego.destroy()
    obstacle.destroy()
    return result


if __name__ == '__main__':
    # 定义场景参数
    scenarios_config = {
        'road_type': ['highway', 'urban'],
        'weather': ['clear', 'rain', 'fog'],
        'ego_speed': [40, 60, 80],
        'obstacle_type': ['vehicle', 'pedestrian'],
    }
    # 生成场景库
    scenarios = generate_scenario_library(scenarios_config)
    print(f'场景库共 {len(scenarios)} 个场景')
    with open('scenario_library.json', 'w') as f:
        json.dump(scenarios, f, ensure_ascii=False, indent=2)
    print('场景库已保存为 scenario_library.json')
    # 批量测试
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    results = []
    for idx, scenario in enumerate(scenarios):
        print(f'[{idx+1}/{len(scenarios)}] 测试 {scenario["id"]}...')
        try:
            result = run_single_scenario(client, world, scenario)
            results.append(result)
            status = 'PASS' if result['passed'] else 'FAIL'
            print(f'  → {status}（最小距离 {result["min_distance_m"]}m）')
        except Exception as e:
            print(f'  → ERROR: {e}')
            results.append({'scenario_id': scenario['id'], 'passed': None})
    # 输出报告
    with open('sil_test_report.csv', 'w', newline='') as f:
        if results and results[0].get('scenario_id'):
            keys = results[0].keys()
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in results:
                writer.writerow(r)
    passed = sum(1 for r in results if r.get('passed'))
    total = sum(1 for r in results if r.get('passed') is not None)
    if total > 0:
        print(f'\n===== SIL 测试汇总 =====')
        print(f'通过: {passed}/{total}（通过率 {passed/total*100:.1f}%）')
        failed = [r for r in results if r.get('passed') is False]
        if failed:
            print('失败场景:')
            for r in failed:
                print(f'  {r["scenario_id"]}: {r.get("weather")}, '
                      f'{r.get("ego_speed")}km/h, 距离{r.get("min_distance_m")}m')
