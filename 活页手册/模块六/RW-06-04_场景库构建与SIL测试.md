# 场景库构建与 SIL 测试验证

> 活页编号：RW-06-04
> 所属模块：模块六 综合项目（CARLA + ROS2）
> 建议课时：2 学时
> 难度等级：★★★
> 前置任务：RW-06-02 LKA、RW-06-03 AEB

---

## 【情境导入】

一辆车通过了 100 个测试场景就安全了吗？不够——真实道路有千万种组合。本任务学"用场景库穷举危险场景，用 SIL 测试批量验证功能"，这是车企量产前的必经之路。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解场景库分类（高速/城区/泊车/恶劣天气）、SIL 概念、SOTIF |
| 技能 | 能设计测试场景并批量跑 SIL 测试、输出报告 |
| 素养 | 理解"安全靠测试说话"的量化验证思维 |

---

## 【知识准备】

**测试层级（V 模型）**

```
需求分析 → MIL（模型在环）→ SIL（软件在环）→ HIL（硬件在环）→ 实车
```

- **SIL**：纯软件环境测试（本任务用 CARLA + Python，无需硬件）
- **HIL**：把真控制器接进仿真环境
- **SOTIF**（ISO 21448）：预期功能安全——功能本身没 bug，但在特定场景下"不够安全"（如雨天摄像头看不清）

**场景库分类**

| 维度 | 示例 |
|---|---|
| 道路类型 | 高速 / 城区 / 停车场 / 乡道 |
| 交通参与者 | 车辆 / 行人 / 骑行者 / 动物 |
| 天气 | 晴 / 雨 / 雾 / 夜 / 强光 |
| 行为模式 | 跟车 / 加塞 / 横穿 / 追尾 / 鬼探头 |

---

## 【任务实施】

### 步骤 1｜定义场景库（参数化场景）

```python
#!/usr/bin/env python3
# 导入 itertools（用于参数组合）
import itertools
# 导入 json（保存场景库）
import json

# 定义场景参数维度
scenarios_config = {
    'road_type': ['highway', 'urban'],       # 道路类型
    'weather': ['clear', 'rain', 'fog'],      # 天气
    'ego_speed': [40, 60, 80],                # 自车速度 km/h
    'obstacle_type': ['vehicle', 'pedestrian'],  # 障碍物类型
}

# 生成所有参数组合（笛卡尔积）→ 场景库
def generate_scenario_library(config):
    # 获取所有维度
    keys = list(config.keys())
    # 笛卡尔积组合
    combinations = list(itertools.product(*[config[k] for k in keys]))
    # 生成场景列表（每个场景是一个字典）
    scenarios = []
    for idx, combo in enumerate(combinations):
        scenario = dict(zip(keys, combo))
        scenario['id'] = f'S{idx:03d}'
        scenarios.append(scenario)
    return scenarios

# 主程序
if __name__ == '__main__':
    # 生成场景库
    scenarios = generate_scenario_library(scenarios_config)
    print(f'场景库共 {len(scenarios)} 个场景')
    # 打印前 3 个示例
    for s in scenarios[:3]:
        print(s)
    # 保存为 JSON
    with open('scenario_library.json', 'w') as f:
        json.dump(scenarios, f, ensure_ascii=False, indent=2)
    print('场景库已保存为 scenario_library.json')
```

### 步骤 2｜CARLA 自动化 SIL 测试

```python
#!/usr/bin/env python3
# 导入 CARLA
import carla
# 导入 json（读取场景库）
import json
# 导入 csv（写测试报告）
import csv
# 导入 time
import time
# 导入 math
import math

# 定义单个场景测试函数（返回测试结果）
def run_single_scenario(client, world, scenario):
    # 获取蓝图库
    bp_lib = world.get_blueprint_library()
    # 设置天气（按场景配置）
    weather_map = {
        'clear': carla.WeatherParameters.ClearNoon,
        'rain': carla.WeatherParameters.HardRainNoon,
        'fog': carla.WeatherParameters.WetCloudySunset
    }
    world.set_weather(weather_map[scenario['weather']])

    # 生成自车
    vehicle_bp = bp_lib.find('vehicle.tesla.model3')
    spawn = world.get_map().get_spawn_points()[0]
    ego = world.spawn_actor(vehicle_bp, spawn)

    # 设置自车速度（场景配置的 km/h → m/s）
    ego_speed_ms = scenario['ego_speed'] / 3.6
    # 生成障碍物（车辆或行人）
    obstacle_bp = bp_lib.find('vehicle.audi.tt' if scenario['obstacle_type'] == 'vehicle'
                              else 'walker.pedestrian.0001')
    # 放置在前方 30m
    loc = ego.get_transform().location
    rot = ego.get_transform().rotation
    obs_loc = carla.Location(
        x=loc.x + 30.0 * math.cos(math.radians(rot.yaw)),
        y=loc.y + 30.0 * math.sin(math.radians(rot.yaw)),
        z=loc.z
    )
    obstacle = world.spawn_actor(obstacle_bp,
        carla.Transform(obs_loc, rot))

    # ---- 模拟 AEB 行为（复用 RW-06-03 逻辑）----
    # 驶向障碍物，记录 TTC 与是否碰撞
    collision = False
    min_distance = 999.0
    # 简化：逐帧移动车辆
    dt = 0.1
    for _ in range(100):  # 最多 10 秒
        # 当前距离
        cur_dist = ego.get_location().distance(obstacle.get_location())
        min_distance = min(min_distance, cur_dist)
        # 简化 AEB：距离 < 5m 时刹车
        if cur_dist < 5.0:
            ego.apply_control(carla.VehicleControl(brake=1.0))
        else:
            ego.apply_control(carla.VehicleControl(
                throttle=0.5, steer=0.0))
        # 碰撞检测（距离 < 2m 算碰撞）
        if cur_dist < 2.0:
            collision = True
            break
        time.sleep(dt)

    # ---- 判定测试结果 ----
    passed = (not collision) and (min_distance > 3.0)
    result = {
        'scenario_id': scenario['id'],
        'road_type': scenario['road_type'],
        'weather': scenario['weather'],
        'ego_speed': scenario['ego_speed'],
        'obstacle': scenario['obstacle_type'],
        'min_distance_m': round(min_distance, 2),
        'collision': collision,
        'passed': passed
    }
    # 清理 actors
    ego.destroy()
    obstacle.destroy()
    return result

# 主程序：批量跑所有场景
if __name__ == '__main__':
    # 连接 CARLA
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    # 读取场景库
    with open('scenario_library.json') as f:
        scenarios = json.load(f)
    # 逐个测试
    results = []
    for idx, scenario in enumerate(scenarios):
        print(f'[{idx+1}/{len(scenarios)}] 测试场景 {scenario["id"]}...')
        try:
            result = run_single_scenario(client, world, scenario)
            results.append(result)
            status = 'PASS' if result['passed'] else 'FAIL'
            print(f'  → {status}（最小距离 {result["min_distance_m"]}m）')
        except Exception as e:
            print(f'  → ERROR: {e}')
            results.append({'scenario_id': scenario['id'], 'passed': None})
    # ---- 输出报告 ----
    # 写 CSV
    with open('sil_test_report.csv', 'w', newline='') as f:
        if results and results[0].get('scenario_id'):
            keys = results[0].keys()
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in results:
                writer.writerow(r)
    # 统计通过率
    passed = sum(1 for r in results if r.get('passed'))
    total = sum(1 for r in results if r.get('passed') is not None)
    if total > 0:
        print(f'\n===== SIL 测试汇总 =====')
        print(f'通过: {passed}/{total}（通过率 {passed/total*100:.1f}%）')
        # 列出失败场景
        failed = [r for r in results if r.get('passed') is False]
        if failed:
            print('失败场景:')
            for r in failed:
                print(f'  {r["scenario_id"]}: {r.get("weather")}, '
                      f'{r.get("ego_speed")}km/h, 距离{r.get("min_distance_m")}m')
```

### 步骤 3｜分析失败场景

打开 `sil_test_report.csv`，分析：
- 哪些**组合条件**下 AEB 失败？（例如：雾天 + 高速 + 行人）
- 失败模式是"误触发"还是"漏触发"？
- 对应 SOTIF：哪种环境让传感器"看不清"？

---

## 【成果提交】

1. `scenario_library.json`（场景库）
2. `sil_test_report.csv`（测试报告）
3. 通过率统计 + 失败场景分析（200 字）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 场景库设计合理 | 25% | | | |
| 测试脚本可运行 | 25% | | | |
| 报告与统计正确 | 20% | | | |
| 失败分析深入 | 20% | | | |
| 报告规范 | 10% | | | |

---

## 【拓展提升】

- **对接 1+X**：《智能网联汽车检测与运维》测试模块
- **对接技能大赛**："自动驾驶场景应用"赛项核心能力
- **思政**：SOTIF 强调"预期功能安全"——功能没 bug 不等于安全，安全要靠持续验证 → 工程师的严谨与责任
- **进阶**：接入 OpenSCENARIO 标准（.xosc）定义场景，与行业工具链对齐

---

## 【反思改进】

记录：为什么 100 个场景的通过不能保证真实道路安全？场景库的覆盖度如何评估？
